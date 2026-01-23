# ToDo: dont forget to convert money from float to int and back
from http import HTTPStatus
from fastapi import FastAPI
import uvicorn
import common
import asyncio
import grpc

import omniscient_pb2_grpc

app = FastAPI()
API_SECRET = common.getFromEnv("API_SECRET")

@app.get("/")
@app.get("/health")
def health():
    return {"message": "Ok"}


@app.get("/add_payment/{secret}/{store}/{amount}")
def add_payment(secret: str, store: str, amount: str):
    if secret != API_SECRET:
        return HTTPStatus(403)

    # strip amount into int
    amount_cleaned = amount.replace("\xa0€", "")  # delete extras
    amount_numerical = int(float(amount_cleaned.replace(',', '.')) * 100)


    resp = add_payment_stub.AddPayment(store, amount_numerical)

    return HTTPStatus(200)


@app.get("/query/{secret}/{date_from}/{date_to}")
def query(secret: str, date_from: str, date_to: str):
    if secret != API_SECRET:
        return HTTPStatus(403)

    resp = query_stub.Query(date_from, date_to)

    return {"total": resp.amount}



# ToDo: add ssl (consult Config())
async def runREST():
    config = uvicorn.config.Config(port=5006, app=app)
    server = uvicorn.Server(config)
    await server.serve()

# utility func to run different coroutines (should have done this in Golang lmao)
async def main():
    await asyncio.gather(runREST())

if __name__ == "__main__":
    # init rpc
    channel = grpc.insecure_channel("localhost:5003")
    add_payment_stub = omniscient_pb2_grpc.AddPaymentStub(channel)
    query_stub = omniscient_pb2_grpc.QueryStub(channel)

    # run rest api in a non-blocking fashion (we can also block tbh, there's not much shit to give)
    asyncio.run(main())