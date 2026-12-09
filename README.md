# grpc-places-demo

A small gRPC service in Python, built to learn gRPC and Protocol Buffers. The domain is points of interest (places), based on the places data I worked with at TomTom.

The service stores a few places in memory and exposes four RPCs that cover three of gRPC's four call types:

| RPC | Type | What it does |
|---|---|---|
| `GetPlace` | Unary | Returns one place by id, or a `NOT_FOUND` error |
| `ListPlaces` | Unary | Returns all places in a category in one response |
| `StreamPlaces` | Server streaming | Streams places in a category back one at a time |
| `UploadPlaces` | Client streaming | Accepts a stream of places, validates each one, and returns a summary of how many were uploaded and rejected |

`UploadPlaces` rejects places with an empty id, coordinates of exactly (0, 0), or latitude/longitude outside valid ranges.

## Project layout

```
places.proto    The contract: messages and the PlaceService definition
server.py       Implements PlaceService and runs the server on port 50051
client.py       Calls each RPC, including an error case and both streaming types
```

The Python code generated from `places.proto` (`places_pb2.py`, `places_pb2_grpc.py`) is not committed. Generate it with the step below.

## Setup

Requires Python 3.10+.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Generate the code

```bash
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. places.proto
```

Run this again whenever `places.proto` changes, then restart the server.

## Run

In one terminal:

```bash
python server.py
```

In a second terminal (with the virtual environment activated):

```bash
python client.py
```

Expected output:

```
GetPlace: Joe's Diner
GetPlace error: StatusCode.NOT_FOUND - No place with id 999
ListPlaces: ["Joe's Diner", 'Nashua Pizza']
StreamPlaces:
  got Joe's Diner
  got Nashua Pizza
UploadPlaces: uploaded=1, rejected=2
Cafes now: ['Main St Coffee', 'Bagel Shop']
```

## Notes

- **One request and response message per RPC.** Each RPC has its own `<Rpc>Request` and `<Rpc>Response` messages (as the Buf linter recommends), so each can gain fields later without affecting the others.
- **Field numbers are the wire format.** Only field numbers and values are sent, not field names. Changing or reusing a number breaks existing clients; removed fields should be marked `reserved`.
- **Default values aren't sent.** In proto3, a field left at its default (0, empty string) is omitted from the bytes.
- **Streaming for large results.** gRPC has a default message size limit of 4 MB, so large result sets are better streamed than returned in one repeated field.
- **Not production ready.** The server uses an insecure (no TLS) port and an in-memory dict.
