import asyncio
import json
import os
from asyncio import sleep
import logging

import nats
from nats.errors import ConnectionClosedError, TimeoutError, NoServersError


NATS_HOST = os.getenv("NATS_HOST", "127.0.0.1")
NATS_PORT = os.getenv("NATS_PORT", "4222")

logger = logging.getLogger()
logging.basicConfig(level=logging.DEBUG)


async def main():
    # NATS Connect
    logger.info("Starting NATS server...")
    await sleep(5)
    nc = await nats.connect(f"nats://{NATS_HOST}:{NATS_PORT}")
    logger.info("Connecté")

    # NATS Listen
    sub = await nc.subscribe("order")
    logger.info("Subscribe")

    # NATS Receive
    while True:
        try:
            logger.info("Début boucle")
            msg = await sub.next_msg(timeout=None)
            logger.info(msg)
            data = json.loads(msg.data.decode())
            customer = data.get("customer", {})
            total_items = len(data.get("total_items", []))
            if total_items > 1:
                item_txt = "items"
            else:
                item_txt = "item"
            logger.info(
                f"INFO:shippingservice:Sending package with {total_items} {item_txt} "
                f"to {customer.get('name', 'Unknown')} at "
                f"{customer.get('address', '')}, {customer.get('postalzip', '')} "
                f"{customer.get('city', '')}"
            )
        except Exception as e:
            logger.info(e)


if __name__ == "__main__":
    asyncio.run(main())