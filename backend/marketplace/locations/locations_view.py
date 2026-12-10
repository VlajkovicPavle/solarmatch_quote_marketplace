from django.http import HttpRequest, JsonResponse
from django.views.decorators.http import require_GET

from marketplace.locations.dto.state_list_request_dto import StateListRequestDTO
from marketplace.locations.locations_service import find_states


@require_GET
def list_states(request: HttpRequest) -> JsonResponse:
    query = StateListRequestDTO.from_query(request.GET).to_filter()
    result = find_states(query)
    return JsonResponse(
        {
            "items": [
                {"code": state.code, "name": state.name} for state in result.items
            ],
            "page": result.page,
            "size": result.size,
            "next_page": result.next_page,
        }
    )
