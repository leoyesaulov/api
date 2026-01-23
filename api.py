# ToDo: dont forget to convert money from float to int and back
from http import HTTPStatus
from fastapi import FastAPI
import uvicorn
import common
import asyncio
import grpc

import omniscient_pb2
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

    payment = omniscient_pb2.Payment(store=store, amount=amount_numerical)
    resp = add_payment_stub.AddPayment(payment)

    return HTTPStatus(200)


@app.get("/query/{secret}/{start_date}/{stop_date}")
def query(secret: str, start_date: str, stop_date: str):
    if secret != API_SECRET:
        return HTTPStatus(403)

    date_query = omniscient_pb2.DateQuery(start_date=start_date, stop_date=stop_date)
    resp = query_stub.Query(date_query)

    return {"total": resp.amount/100}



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
    channel = grpc.insecure_channel(target="localhost:5003")
    add_payment_stub = omniscient_pb2_grpc.AddPaymentStub(channel=channel)
    query_stub = omniscient_pb2_grpc.QueryStub(channel=channel)

    # run rest api in a non-blocking fashion (we can also block tbh, there's not much shit to give)
    asyncio.run(main())