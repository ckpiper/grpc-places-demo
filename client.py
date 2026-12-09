import grpc

import places_pb2
import places_pb2_grpc


def main():
    # Open a connection to the server and create the stub
    with grpc.insecure_channel("localhost:50051") as channel:
        stub = places_pb2_grpc.PlaceServiceStub(channel)

        # 1. Unary: get one place
        resp = stub.GetPlace(places_pb2.GetPlaceRequest(id="1"))
        print("GetPlace:", resp.place.name)

        # 2. Unary with an error: id that doesn't exist
        try:
            stub.GetPlace(places_pb2.GetPlaceRequest(id="999"))
        except grpc.RpcError as e:
            print("GetPlace error:", e.code(), "-", e.details())

        # 3. Unary: list all restaurants in one response
        resp = stub.ListPlaces(places_pb2.ListPlacesRequest(category="restaurant"))
        print("ListPlaces:", [p.name for p in resp.places])

        # 4. Server streaming: places arrive one at a time
        print("StreamPlaces:")
        for r in stub.StreamPlaces(places_pb2.StreamPlacesRequest(category="restaurant")):
            print("  got", r.place.name)

        # 5. Client streaming: send several places, get one summary
        new_places = [
            places_pb2.Place(id="4", name="Bagel Shop", category="cafe", lat=42.76, lon=-71.46),
            places_pb2.Place(id="5", name="Bad Coordinates", category="cafe", lat=0, lon=0),
            places_pb2.Place(id="6", name="Way Off", category="cafe", lat=95, lon=-71.46),
        ]

        def upload_requests():
            for p in new_places:
                yield places_pb2.UploadPlacesRequest(place=p)

        summary = stub.UploadPlaces(upload_requests())
        print(f"UploadPlaces: uploaded={summary.uploaded_count}, rejected={summary.rejected_count}")

        # 6. Check the upload worked
        resp = stub.ListPlaces(places_pb2.ListPlacesRequest(category="cafe"))
        print("Cafes now:", [p.name for p in resp.places])


if __name__ == "__main__":
    main()