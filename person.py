import datetime
from typing import Optional
from dataclasses import dataclass

from cryptography import (
    key_pair_generation,
    str_to_int,
    int_to_str,
    encrypt_text_block,
    decrypt_text_block,
)
from network import Packet, AVIALABLE_PACKET_TYPE


@dataclass
class PublicKey:
    n: int
    e: int


class Person:
    def __init__(self, name: str):
        self.name = name
        self.private_key: Optional[int] = None
        self.my_public_key: Optional[PublicKey] = None
        self.available_persons: list["Person"] = []
        self.inbox: list[Packet] = []
        self._history: list[tuple[Packet, str]] = []

    # def public(self):
    #     p = Person(self.name)
    #     p.my_public_key = self.my_public_key
    #     return p

    def process_inbox(self):
        for packet in self.inbox:
            if packet.type == "encoded":
                print(f"📥 Receive one encoded message from {packet.sender}")
                decoded = self.decrypt_message(packet.cipher)
                print(f"🔓 Decoded message is : {decoded}")
                self._history.append((packet, decoded))
            else:
                print(f"Unkown Packet : {packet}")
                self._history.append((packet, "unknown"))
        self.inbox = []

    def wrap_packet(self, type, dict_args):
        class_type = AVIALABLE_PACKET_TYPE.get(type)
        if class_type is None:
            return Warning(
                f"Issue when developpping, packet type {type} doesn't exist, available are {AVIALABLE_PACKET_TYPE.keys()}"
            )

        return class_type(
            type=type, sender=self.name, timestamp=datetime.datetime.now(), **dict_args
        )

    def generate_keys(self, N=None, override=False):
        if self.private_key and not override:
            return Warning(
                "You already have keys, if you regenerate new ones everything linked to it will be lost, use override if necessary"
            )
        if N is not None:
            (n, e), self.private_key = key_pair_generation(N)
        else:
            (n, e), self.private_key = key_pair_generation()
        self.my_public_key = PublicKey(n, e)
        print(f"🔑 Key generation successful for {self.name}")

    def encrypt_message(self, message: str, to_whom: "Person", wrap_packet=True):
        int_m = str_to_int(message)
        list_block = []
        n, e = to_whom.my_public_key.n, to_whom.my_public_key.e
        while int_m > n:
            list_block.append(str(int_m)[-3 * (len(str(n)) // 3) :])
            int_m = int(str(int_m)[: -3 * (len(str(n)) // 3)])
        list_block.append(int_m)
        list_cipher_block = []
        for block in list_block:
            list_cipher_block.append(encrypt_text_block(int(block), n, e))

        if wrap_packet:
            return self.wrap_packet(
                "encoded", {"receiver": to_whom.name, "cipher": list_cipher_block[::-1]}
            )
        return list_cipher_block

    def decrypt_message(self, cipher: list[int] | int):
        if not self.private_key:
            raise ValueError(
                "ERROR : You can't uncipher messages if you don't have a private_key"
            )

        if isinstance(cipher, int):
            cipher = [cipher]
        finalmessage = ""
        for ciph in cipher:
            # TODO spped up computation with d_P, d_Q, q_{inv}
            decrypt = decrypt_text_block(ciph, self.private_key, self.my_public_key.n)
            finalmessage += int_to_str(decrypt)
        return finalmessage
