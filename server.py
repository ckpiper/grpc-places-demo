from concurrent import futures

import grpc

import places_pb2
import places_pb2_grpc

# Our "database": a dict of id -> Place
PLACES = {
    "1": places_pb2.Place(id="1", name="Joe's Diner", category="restaurant", lat=42.765, lon=-71.467),
    "2": places_pb2.Place(id="2", name="Main St Coffee", category="cafe", lat=42.759, lon=-71.464),
    "3": places_pb2.Place(id="3", name="Nashua Pizza", category="restaurant", lat=42.771, lon=-71.455),
}


def is_valid(place):
    """Same kind of check as the Overture coordinate validation."""
    return (
        place.id != ""
        and -90 <= place.lat <= 90
        and -180 <= place.lon <= 180
        and not (place.lat == 0 and place.lon == 0)
    )


class PlaceService(places_pb2_grpc.PlaceServiceServicer):

    # Unary: one request in, one response out
    def GetPlace(self, request, context):
        place = PLACES.get(request.id)
        if place is None:
            context.abort(grpc.StatusCode.NOT_FOUND, f"No place with id {request.id}")
        return places_pb2.GetPlaceResponse(place=place)

    # Unary: return all matches in one response
    def ListPlaces(self, request, context):
        matches = [p for p in PLACES.values() if p.category == request.category]
        return places_pb2.ListPlacesResponse(places=matches)

    # Server streaming: yield one response at a time
    def StreamPlaces(self, request, context):
        for p in PLACES.values():
            if p.category == request.category:
                yield places_pb2.StreamPlacesResponse(place=p)

    # Client streaming: loop over everything the client sends
    def UploadPlaces(self, request_iterator, context):
        uploaded = 0
        rejected = 0
        for req in request_iterator:
            if is_valid(req.place):
                PLACES[req.place.id] = req.place
                uploaded += 1
            else:
                rejected += 1
        return places_pb2.UploadPlacesResponse(uploaded_count=uploaded, rejected_count=rejected)


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    places_pb2_grpc.add_PlaceServiceServicer_to_server(PlaceService(), server)
    server.add_insecure_port("[::]:50051")
    server.start()
    print("PlaceService running on port 50051")
    server.wait_for_termination()


if __name__ == "__main__":
    serve()
