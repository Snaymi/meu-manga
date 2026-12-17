"""Sequential v1.7 production coordinator; generation is supplied by the tool adapter."""
from __future__ import annotations

from typing import Any, Callable

import braincheck
import publication

PUBLISHABLE = {"PUBLISHED", "PUBLISHED_WITH_AUTHOR_EXCEPTIONS", "ALREADY_PUBLISHED", "RESUMED_PUBLISHED"}


class BatchError(ValueError):
    """The requested batch cannot safely proceed."""


def _with_metrics(result: dict[str, Any]) -> dict[str, Any]:
    events = []
    for page in result.get("page_results", []):
        publication_result = page.get("publication") if isinstance(page, dict) else None
        event = publication_result.get("event") if isinstance(publication_result, dict) else None
        if isinstance(event, dict):
            events.append(event)
    result["metrics"] = summarize_v17_metrics([result], events)
    return result


def _nonnegative_number(value: Any) -> int | float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        return None
    return value


def run_batch(page_numbers: list[int], authorization: dict[str, Any], *, sequence_route,
              generate_and_review: Callable[[int, int, dict[str, Any] | None, str | None], dict[str, Any]],
              make_publication_request: Callable[[int, dict[str, Any]], dict[str, Any]],
              publish: Callable[..., dict[str, Any]] = publication.publish_request,
              on_published: Callable[[int, str], None] | None = None,
              max_candidate_calls: int = braincheck.MAX_GENERATION_CALLS_PER_PAGE) -> dict[str, Any]:
    """Run an authorized, contiguous batch sequentially and publish conforming pages.

    `generate_and_review` is the adapter for the actual approved image tool and
    required visual review. This coordinator never invents a review or generates
    pixels itself. A response contains `image_generated`, `review`, and, for a
    conforming candidate, `publication_context`; failed material findings need
    a concrete `next_attempt_strategy` before another call is allowed.
    """
    if authorization.get("type") != "BATCH_PRODUCTION" or authorization.get("status") != "AUTHORIZED":
        raise BatchError("lote sem autorização de produção explícita")
    if (not isinstance(authorization.get("batch_id"), str) or not authorization["batch_id"].strip()
            or not isinstance(authorization.get("authorized_by"), str)
            or not authorization["authorized_by"].strip()
            or not isinstance(authorization.get("evidence"), str)
            or not authorization["evidence"].strip()):
        raise BatchError("autorização de lote requer ID, autor e evidência")
    scope = authorization.get("scope_pages")
    if (not isinstance(scope, list) or not scope
            or any(not isinstance(n, int) or isinstance(n, bool) or n < 1 for n in scope)
            or len(set(scope)) != len(scope)):
        raise BatchError("scope_pages ausente, inválido ou duplicado")
    if (not page_numbers or any(not isinstance(n, int) or isinstance(n, bool) for n in page_numbers)
            or page_numbers != list(range(page_numbers[0], page_numbers[0] + len(page_numbers)))):
        raise BatchError("lote precisa listar páginas inteiras em sequência crescente e contínua")
    if any(number not in scope for number in page_numbers):
        raise BatchError("lote solicitado contém página fora da autorização")
    if (not isinstance(max_candidate_calls, int) or isinstance(max_candidate_calls, bool)
            or max_candidate_calls < 1 or max_candidate_calls > braincheck.MAX_GENERATION_CALLS_PER_PAGE):
        raise BatchError("limite de candidatas inválido")
    route = sequence_route
    sequence = braincheck.inspect_sequence(route)
    if sequence.get("status") != "PRONTO" or sequence.get("next_page") != page_numbers[0]:
        raise BatchError("sequência oficial bloqueada ou incompatível com a primeira página do lote")
    try:
        for official_page in sequence.get("pages", []):
            publication.verify_png(route / f"{official_page:03d}.png")
    except (OSError, publication.PublicationError) as exc:
        raise BatchError("a sequência oficial contém página que não pode ser decodificada integralmente") from exc

    result: dict[str, Any] = {
        "protocol_version": "1.7", "batch_id": authorization.get("batch_id"),
        "pages_authorized": list(page_numbers), "pages_completed": [],
        "pages_pending": list(page_numbers), "page_results": [], "status": "RUNNING",
    }
    previous: dict[str, Any] | None = None
    prior_published_path: str | None = None
    for page_number in page_numbers:
        attempts: list[dict[str, Any]] = []
        strategy: str | None = None
        page_result: dict[str, Any] = {"page_number": page_number, "attempts": attempts}
        for attempt in range(1, max_candidate_calls + 1):
            try:
                response = generate_and_review(page_number, attempt, previous, strategy)
            except Exception as exc:
                attempts.append({"attempt": attempt, "status": "TOOL_OR_REVIEW_ERROR",
                                 "error": str(exc)})
                page_result.update({"status": "BLOCKED", "reason": "falha no adaptador de geração/revisão"})
                break
            if not isinstance(response, dict):
                raise BatchError(f"adapter retornou resposta inválida na página {page_number}")
            image_generated = response.get("image_generated") is True
            tool_invocations = response.get("tool_invocations")
            if not isinstance(tool_invocations, int) or isinstance(tool_invocations, bool) or tool_invocations < 0:
                tool_invocations = None
            generation_calls = response.get("generation_calls")
            if not isinstance(generation_calls, int) or isinstance(generation_calls, bool) or generation_calls < 0:
                generation_calls = 1 if image_generated else 0
            images_generated = response.get("images_generated")
            if not isinstance(images_generated, int) or isinstance(images_generated, bool) or images_generated < 0:
                images_generated = 1 if image_generated else 0
            elapsed_seconds = _nonnegative_number(response.get("elapsed_seconds"))
            credits_consumed = _nonnegative_number(response.get("credits_consumed"))
            review = response.get("review")
            if not isinstance(review, dict):
                attempts.append({"attempt": attempt, "image_generated": image_generated,
                                 "tool_invocations": tool_invocations,
                                 "generation_calls": generation_calls, "images_generated": images_generated,
                                 "elapsed_seconds": elapsed_seconds, "credits_consumed": credits_consumed,
                                 "status": "BLOCKED_REVIEW_MISSING"})
                page_result.update({"status": "BLOCKED", "reason": "revisão completa ausente"})
                break
            findings = review.get("findings")
            if not isinstance(findings, list):
                attempts.append({"attempt": attempt, "image_generated": image_generated,
                                 "tool_invocations": tool_invocations,
                                 "generation_calls": generation_calls, "images_generated": images_generated,
                                 "elapsed_seconds": elapsed_seconds, "credits_consumed": credits_consumed,
                                 "status": "BLOCKED_REVIEW_MALFORMED"})
                page_result.update({"status": "BLOCKED", "reason": "lista de achados da revisão ausente ou inválida"})
                break
            material_failures = [finding for finding in findings
                                 if isinstance(finding, dict) and finding.get("result") == "FAIL"
                                 and finding.get("impact_material") is True]
            conforming = (
                image_generated and review.get("review_complete") is True
                and review.get("technical_review") in publication.PASS_STATES
                and review.get("artistic_review") in publication.PASS_STATES
                and not material_failures
            )
            attempts.append({"attempt": attempt, "image_generated": image_generated,
                             "tool_invocations": tool_invocations,
                             "generation_calls": generation_calls, "images_generated": images_generated,
                             "elapsed_seconds": elapsed_seconds, "credits_consumed": credits_consumed,
                             "candidate_id": response.get("candidate_id"),
                             "technical_review": review.get("technical_review"),
                             "artistic_review": review.get("artistic_review"),
                             "material_failures": [item.get("finding_id") for item in material_failures],
                             "status": "CONFORMING" if conforming else "REJECTED_OR_INCOMPLETE"})
            if conforming:
                context = response.get("publication_context")
                if not isinstance(context, dict):
                    page_result.update({"status": "BLOCKED", "reason": "contexto de publicação ausente"})
                    break
                request = make_publication_request(page_number, context)
                try:
                    published = publish(request, expected_batch_id=authorization["batch_id"])
                except (OSError, publication.PublicationError) as exc:
                    page_result.update({"status": "BLOCKED", "reason": str(exc)})
                    break
                if published.get("status") not in PUBLISHABLE:
                    page_result.update({"status": "BLOCKED", "reason": published.get("status")})
                    break
                destination = str(published["destination"])
                page_result.update({"status": published["status"], "publication": published})
                result["pages_completed"].append(page_number)
                result["pages_pending"].remove(page_number)
                if on_published:
                    try:
                        on_published(page_number, destination)
                    except Exception as exc:
                        page_result.update({"status": "PUBLISHED_CONTINUITY_UPDATE_FAILED",
                                            "continuity_error": str(exc)})
                        result["page_results"].append(page_result)
                        result["status"] = "BLOCKED_AFTER_PUBLICATION"
                        result["stopped_at_page"] = page_number
                        result["last_verified_published_path"] = destination
                        return _with_metrics(result)
                previous = {"page_number": page_number, "publication": published}
                prior_published_path = destination
                break

            if not image_generated:
                page_result.update({"status": "BLOCKED", "reason": "nenhuma candidata íntegra gerada"})
                break
            if not material_failures:
                page_result.update({"status": "REJECTED_NOT_PROMOTED",
                                    "reason": "revisão incompleta ou estado não conforme sem falha corrigível"})
                break
            next_strategy = response.get("next_attempt_strategy")
            if attempt == max_candidate_calls or not isinstance(next_strategy, str) or not next_strategy.strip():
                page_result.update({"status": "REJECTED_NOT_PROMOTED",
                                    "reason": "orçamento de correção esgotado ou estratégia direcionada ausente"})
                break
            strategy = next_strategy.strip()
            previous = {"page_number": page_number, "review": review,
                        "candidate_id": response.get("candidate_id"),
                        "next_attempt_strategy": strategy}
        result["page_results"].append(page_result)
        if page_result.get("status") not in PUBLISHABLE:
            result["status"] = "BLOCKED_AT_PAGE"
            result["stopped_at_page"] = page_number
            result["last_verified_published_path"] = prior_published_path
            return _with_metrics(result)
    result["status"] = "COMPLETED"
    result["last_verified_published_path"] = prior_published_path
    return _with_metrics(result)


def summarize_v17_metrics(run_records: list[dict[str, Any]], publication_events: list[dict[str, Any]],
                          author_decisions: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Aggregate only v1.7 records. v1.6 GTL totals stay in their own report."""
    page_runs: dict[int, dict[str, Any]] = {}
    authorized_pages: set[int] = set()
    for record in run_records:
        if not isinstance(record, dict):
            continue
        for number in record.get("pages_authorized", []) if isinstance(record.get("pages_authorized"), list) else []:
            if isinstance(number, int) and not isinstance(number, bool):
                authorized_pages.add(number)
        nested = record.get("page_results")
        if isinstance(nested, list):
            for page_result in nested:
                if isinstance(page_result, dict) and isinstance(page_result.get("page_number"), int):
                    page_runs[page_result["page_number"]] = page_result
        page_number = record.get("page_number")
        if isinstance(page_number, int) and not isinstance(page_number, bool):
            page_runs[page_number] = record
            authorized_pages.add(page_number)
    events = [item for item in publication_events if isinstance(item, dict)
              and item.get("event_type") == "OFFICIAL_PUBLICATION"
              and item.get("publication_status") in PUBLISHABLE]
    unique_events = {item.get("event_id", f"{item.get('page_id')}:{item.get('candidate_sha256')}"): item for item in events}
    events = list(unique_events.values())
    published_numbers = {item.get("page_number") for item in events}
    decisions = [item for item in (author_decisions or []) if isinstance(item, dict)
                 and item.get("status") in {"AUTHOR_APPROVED", "AUTHOR_APPROVED_WITH_EXCEPTIONS"}]
    author_approved = {item.get("page_number") for item in decisions}
    author_approved.update(item.get("page_number") for item in events
                           if item.get("author_approval") in {"AUTHOR_APPROVED", "AUTHOR_APPROVED_WITH_EXCEPTIONS"})
    exceptional_approvals = {item.get("page_number") for item in decisions
                             if item.get("status") == "AUTHOR_APPROVED_WITH_EXCEPTIONS"}
    exceptional_approvals.update(item.get("page_number") for item in events
                                 if item.get("author_approval") == "AUTHOR_APPROVED_WITH_EXCEPTIONS")
    material_conforming = {page for page, record in page_runs.items()
                           if any(attempt.get("technical_review") in publication.PASS_STATES
                                  for attempt in record.get("attempts", []) if isinstance(attempt, dict))}
    rejected_pages = {page for page, record in page_runs.items()
                      if record.get("status") == "REJECTED_NOT_PROMOTED"}
    avoided = {item.get("page_number") for item in decisions if item.get("regeneration_avoided") is True}
    avoided.update(item.get("page_number") for item in events
                   if item.get("regeneration_avoided_by_author_decision") is True)
    rejected_candidate_ids = {(page, attempt.get("candidate_id"))
                              for page, record in page_runs.items()
                              for attempt in record.get("attempts", []) if isinstance(attempt, dict)
                              and attempt.get("status") == "REJECTED_OR_INCOMPLETE"}
    published_candidate_ids = {(item.get("page_number"), item.get("candidate_id")) for item in events}
    rejected_unpromoted = rejected_candidate_ids - published_candidate_ids
    known_tool_invocations = [attempt["tool_invocations"] for item in page_runs.values()
                              for attempt in item.get("attempts", [])
                              if isinstance(attempt.get("tool_invocations"), int)]
    known_credit_values = [attempt["credits_consumed"] for item in page_runs.values()
                           for attempt in item.get("attempts", [])
                           if attempt.get("credits_consumed") is not None]
    elapsed_values = [attempt["elapsed_seconds"] for item in page_runs.values()
                      for attempt in item.get("attempts", [])
                      if attempt.get("elapsed_seconds") is not None]
    return {
        "protocol_version": "1.7",
        "pages_authorized": len(authorized_pages),
        "pages_completed": sum(1 for item in page_runs.values() if item.get("status") in PUBLISHABLE),
        "pages_pending": len(authorized_pages - set(page_runs))
                         + sum(1 for item in page_runs.values() if item.get("status") not in PUBLISHABLE),
        "batch_attempts": sum(len(item.get("attempts", [])) for item in page_runs.values()),
        "tool_invocations": sum(known_tool_invocations) if known_tool_invocations else None,
        "calls_with_tool_invocation_unknown": sum(1 for item in page_runs.values()
                                                  for attempt in item.get("attempts", [])
                                                  if attempt.get("tool_invocations") is None),
        "generation_calls": sum(attempt.get("generation_calls", 0) for item in page_runs.values()
                                 for attempt in item.get("attempts", [])),
        "images_generated": sum(attempt.get("images_generated", 0) for item in page_runs.values()
                                 for attempt in item.get("attempts", [])),
        "credits_consumed_known": sum(known_credit_values) if known_credit_values else None,
        "calls_with_credit_unknown": sum(1 for item in page_runs.values()
                                         for attempt in item.get("attempts", [])
                                         if attempt.get("credits_consumed") is None
                                         and (attempt.get("tool_invocations") is None
                                              or attempt.get("tool_invocations", 0) > 0)),
        "elapsed_seconds_observed": sum(elapsed_values) if elapsed_values else None,
        "elapsed_time_measurements": sum(1 for item in page_runs.values()
                                         for attempt in item.get("attempts", [])
                                         if attempt.get("elapsed_seconds") is not None),
        "rejected_candidates": len(rejected_candidate_ids),
        "regenerations": sum(max(0, sum(attempt.get("images_generated", 0) for attempt in item.get("attempts", [])) - 1)
                             for item in page_runs.values()),
        "technical_conforming_pages": len(material_conforming | {
            item.get("page_number") for item in events
            if item.get("technical_review") in publication.PASS_STATES}),
        "author_approved_pages": len(author_approved),
        "author_approved_with_exceptions_pages": len(exceptional_approvals),
        "officially_saved_pages": len(published_numbers),
        "autonomous_publications": sum(1 for item in events if item.get("publication_type") == "AUTONOMOUS_BATCH"),
        "exceptional_publications": sum(1 for item in events if item.get("publication_type") == "AUTHOR_EXCEPTION"),
        "rejected_candidates_without_promotion": len(rejected_unpromoted),
        "pages_rejected_without_promotion": len(rejected_pages),
        "regenerations_avoided_by_author_decision": len(avoided),
    }
