import math
import time
import streamlit as st
from datetime import datetime
from cracking_tools import process_factorization_result, pollards_rho, trial_division
from cryptography import N
from estimation_cracking_time import (
    estimate_brute_force_time,
    estimate_pollard_rho_time,
    human_time,
)
from network import Network
from person import Person


st.set_page_config(page_title="RSA Network Simulation", layout="wide")
st.title("🔐 RSA Network Simulation & Cracking Tools")

# Initialize session state
if "people" not in st.session_state:
    st.session_state.people = {}
if "network" not in st.session_state:
    st.session_state.network = Network()
if "message_log" not in st.session_state:
    st.session_state.message_log = []
if "N" not in st.session_state:
    st.session_state.N = N
if "time_per_mod" not in st.session_state:
    t1 = time.time()
    for _ in range(100000):
        _ = 123456789 % 65537
        pow(123456, 789, 123)
    t2 = time.time()
    st.session_state.time_per_mod = (t2 - t1) / 100000 / 2
    print(
        "Estimated time per modular exponentiation/modular:",
        st.session_state.time_per_mod,
    )


def truncate_key(key_value, max_length=20):
    """Truncate long keys for display"""
    if key_value is None:
        return "Not generated"
    key_str = str(key_value)
    if len(key_str) > max_length:
        return f"{key_str[:max_length]}...({len(key_str)} digits)"
    return key_str


def create_person_card(person_name, person):
    """Create a card for each person showing their attributes and actions"""
    with st.container():
        col1, col2, col3 = st.columns([2, 3, 2])

        with col1:
            st.subheader(f"👤 {person_name}")
            st.write(
                f"**Status:** {'🔑 Keys Generated' if person.my_public_key else '❌ No Keys'}"
            )
            if person.my_public_key:
                if st.button("Force regeneration (⚠️)", key=f"force_gen_{person_name}"):
                    person.generate_keys(st.session_state.N, override=True)

        with col2:
            if person.my_public_key:
                st.write("**Public Key (n):**")
                st.code(truncate_key(person.my_public_key.n), language="text")
                st.write("**Public Key (e):**")
                st.code(truncate_key(person.my_public_key.e), language="text")
            else:
                st.write("🔑 Generate keys to see public key")

        with col3:
            if not person.my_public_key:
                if st.button(f"Generate Keys", key=f"gen_{person_name}"):
                    person.generate_keys(st.session_state.N)
                    st.rerun()
            else:
                st.write("**Private Key:**")
                st.code(truncate_key(person.private_key), language="text")

            # Message count indicators
            inbox_count = len(person.inbox)
            history_count = len(person._history)
            st.write(f"📥 Inbox: {inbox_count} messages")
            st.write(f"📚 History: {history_count} messages")

            if inbox_count > 0:
                if st.button(f"Process Inbox", key=f"process_{person_name}"):
                    person.process_inbox()
                    st.rerun()

        st.divider()


def display_network_flow():
    """Display network visualization with encrypted data highlighting"""
    st.subheader("🌐 Network Data Flow")

    # Network status
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total People", len(st.session_state.people))
    with col2:
        st.metric("Listeners", len(st.session_state.network.listeners_inbox))
    with col3:
        st.metric("Interceptors", len(st.session_state.network.interceptors))

    # Show recent message flow
    if st.session_state.message_log:
        st.write("**Recent Network Activity:**")
        for i, log_entry in enumerate(st.session_state.message_log[-5:]):
            with st.expander(f"Message {i+1} - {log_entry['timestamp']}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**From:** {log_entry['sender']}")
                    st.write(f"**To:** {log_entry['receiver']}")
                    st.write(f"**Type:** {log_entry['type']}")
                with col2:
                    if log_entry["type"] == "encoded":
                        st.write("🔒 **Encrypted Data:**")
                        st.code(f"Cipher blocks: {len(log_entry['cipher'])} blocks")
                        st.code(
                            f"Sample block: {str(log_entry['cipher'][0])[:50]}..."
                            if log_entry["cipher"]
                            else "No cipher"
                        )
                    else:
                        st.write("📝 **Plain Text:**")
                        st.code(log_entry.get("message", "No message"))


def display_unified_messages():
    """Display merged inbox and history for each person"""
    st.subheader("💬 Message Flow & History")

    for person_name, person in st.session_state.people.items():
        with st.expander(f"📱 {person_name}'s Messages"):
            # Current inbox
            if person.inbox:
                st.write("**📥 Current Inbox:**")

                col1, col2 = st.columns([3, 1])
                with col2:
                    if st.button("Decrypt All Messages", key=f"decrypt_{person_name}"):
                        person.process_inbox()
                        st.rerun()
                for i, packet in enumerate(person.inbox):
                    with col1:
                        st.write(f"Message {i+1}:")
                        if packet.type == "encoded":
                            st.write("🔒 **Encrypted Message**")
                            st.code(
                                f"Sender: {packet.sender} | Cipher blocks: {len(packet.cipher)}"
                            )
                        else:
                            st.write("📝 **Plain Message**")
                            st.code(f"Sender: {packet.sender} | Type: {packet.type}")

            # Message history
            if person._history:
                st.write("**📚 Message History:**")
                for i, (packet, decoded) in enumerate(person._history):
                    col1, col2 = st.columns([4, 1])
                    with col1:
                        if packet.type == "encoded":
                            st.write(f"🔒 **Encrypted → Decrypted**")
                            st.code(f"From: {packet.sender} | Decrypted: {decoded}")
                        else:
                            st.write(f"📝 **{packet.type.title()}**")
                            st.code(f"From: {packet.sender} | Content: {decoded}")
                    with col2:
                        st.write(f"Time: {packet.timestamp}")


def rsa_cracking_tools():
    """Section for RSA cracking tools and analysis"""
    st.subheader("🛠️ RSA Cracking Tools")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Key Analysis:**")
        if st.session_state.people:
            selected_person = st.selectbox(
                "Select person to analyze", list(st.session_state.people.keys())
            )
            person = st.session_state.people[selected_person]

            if person.my_public_key:
                n = person.my_public_key.n
                e = person.my_public_key.e

                st.write(f"**Modulus (n):** {len(bin(n))-2} bits")
                st.write(f"**Public Exponent (e):** {e}")

                # Basic analysis
                if e == 65537:
                    st.success("✅ Using standard public exponent (65537)")
                else:
                    st.warning("⚠️ Non-standard public exponent")

                # Factor analysis (simplified)
                n_str = str(n)
                if len(n_str) < 20:
                    st.warning("⚠️ Very small modulus - easily factorable")
                elif len(n_str) < 50:
                    st.warning("⚠️ Small modulus - potentially vulnerable")
                else:
                    st.info("ℹ️ Large modulus - good security")

    with col2:
        st.write("**Attack Simulation:**")
        available_cracking = {
            "Brute Force (Small Keys)": trial_division,
            "Pollard's Rho": pollards_rho,
            # TODO ?
            # "Fermat's Factorization",
            # "Wiener's Attack",
            # "Common Modulus Attack"
        }
        available_cracking_time = {
            "Brute Force (Small Keys)": estimate_brute_force_time,
            "Pollard's Rho": estimate_pollard_rho_time,
        }

        attack_type = st.selectbox("Attack Type", available_cracking.keys())

        colbis1, colbis2 = st.columns(2)
        if colbis1.button("Simulate Attack"):
            t = available_cracking_time[attack_type](
                p_bits=st.session_state.N, time_per_mod=st.session_state.time_per_mod
            )
            st.info(f"Attack would take around {t}")
        if colbis2.button("Process Attack"):
            t = available_cracking_time[attack_type](
                p_bits=st.session_state.N, time_per_mod=st.session_state.time_per_mod
            )
            st.info(f"Attacking with {attack_type} !! (estimation {t})")
            t1 = time.time()
            factor = available_cracking[attack_type](person.my_public_key.n)
            res = process_factorization_result(
                person.my_public_key.n, factor, person.my_public_key.e
            )
            st.write(
                f"Factorization and private key in {human_time(time.time()-t1)}:\n {res}"
            )


# Sidebar: Add persons
with st.sidebar:
    st.header("👥 Add a Person")
    new_name = st.text_input("Person name")
    is_listener = st.checkbox("Is listener ?")
    is_interceptor = st.checkbox("Is Interceptor ?")
    if st.button("Create Person"):
        if new_name and new_name not in st.session_state.people:
            st.session_state.people[new_name] = Person(new_name)
            if is_listener:
                st.session_state.network.add_listener_inbox(
                    st.session_state.people[new_name].inbox
                )
            elif is_interceptor:
                st.session_state.network.add_interceptor(
                    st.session_state.people[new_name]
                )
            st.rerun()

    st.header("🔧 Quick Actions")
    if st.button("🔑 Generate All Keys"):
        for person in st.session_state.people.values():
            person.generate_keys(st.session_state.N)
        st.rerun()

    if st.button("🧹 Clear All Messages"):
        for person in st.session_state.people.values():
            person.inbox.clear()
            person._history.clear()
        st.session_state.message_log.clear()
        st.rerun()

    if st.button("🎶 Add Trio (Alice, Bob, Eve)"):
        st.session_state.people["Alice"] = Person("Alice")
        st.session_state.people["Bob"] = Person("Bob")
        st.session_state.people["Eve"] = Person("Eve")
        st.session_state.network.add_listener_inbox(
            st.session_state.people["Eve"].inbox
        )
        st.rerun()

    st.header("⚙️ Configuration")
    new_N = st.text_input(
        f"Number of bits for p and q (currently {st.session_state.N})"
    )
    if st.button("Change number"):
        st.session_state.N = int(new_N)
        st.rerun()


# Main content
people = st.session_state.people

if people:
    # Person cards section
    st.header("👥 People in the Network")
    for person_name, person in st.session_state.people.items():
        create_person_card(person_name, person)

    # Network visualization
    display_network_flow()

    # Messaging section
    st.header("📤 Send a Message")
    if len(people) >= 2:
        col1, col2, col3 = st.columns(3)
        with col1:
            sender_name = st.selectbox("Sender", list(people.keys()))
        with col2:
            recipient_name = st.selectbox(
                "Recipient", [p for p in people if p != sender_name]
            )
        with col3:
            message = st.text_input("Message")

        if st.button("Send Encrypted Message"):
            sender = people[sender_name]
            recipient = people[recipient_name]

            if not sender.my_public_key or not recipient.my_public_key:
                st.error("Both sender and recipient must have generated keys!")
            else:
                st.success(f"🔒 Message encryption with puclic key of {recipient_name}")
                packet = sender.encrypt_message(message, recipient)
                st.session_state.network.send(recipient.inbox, packet)

                # Log the message
                st.session_state.message_log.append(
                    {
                        "timestamp": datetime.now().strftime("%H:%M:%S"),
                        "sender": sender_name,
                        "receiver": recipient_name,
                        "type": "encoded",
                        "cipher": packet.cipher,
                    }
                )

                st.rerun()

    # Unified message display
    display_unified_messages()

    # RSA cracking tools
    rsa_cracking_tools()

else:
    st.info("👆 Add some people to the network using the sidebar to get started!")
