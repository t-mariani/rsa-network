from dataclasses import dataclass
from typing import Literal


class Network:
    def __init__(self):
        self.nodes = {}
        self.listeners_inbox = []
        # Interceptors cascade and send one output : TODO add other cases
        self.interceptors = []

    def add_listener_inbox(self, listener_inbox):
        self.listeners_inbox.append(listener_inbox)

    def add_interceptor(self, interceptor):
        self.interceptors.append(interceptor)

    def send(self, receptor_inbox: list, packet: str):
        for interceptor in self.interceptors:
            packet = interceptor.alter(packet)

        receptor_inbox.append(packet)

        for listner_inbox in self.listeners_inbox:
            listner_inbox.append(packet)


@dataclass
class Packet:
    type: Literal["encoded", "signed"]
    timestamp: str
    sender: str
    receiver: str


AVIALABLE_PACKET_TYPE: dict[str, Packet] = {}


def register_packet_type(type_):

    def wrapper(cls_):
        AVIALABLE_PACKET_TYPE[type_] = cls_
        return cls_

    return wrapper


@dataclass
@register_packet_type("encoded")
class EncodedMessage(Packet):
    cipher: list[int]


@dataclass
@register_packet_type("signed")
class SignedMessage(Packet):
    pass
