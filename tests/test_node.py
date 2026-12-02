"""Tes jaringan node dan integrasi dua node pada localhost."""

from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

from core import Block, mine
from node.network import Network, send
from node.node import Node
from node.run import parse_args

REPO_ROOT = Path(__file__).resolve().parent.parent


def free_node_ports(count: int) -> list[int]:
    sockets: list[socket.socket] = []
    try:
        for port in range(5000, 5000 + 8):
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            try:
                sock.bind(("127.0.0.1", port))
            except OSError:
                sock.close()
                continue
            sockets.append(sock)
            if len(sockets) == count:
                return [sock.getsockname()[1] for sock in sockets]
        pytest.skip("Tidak tersedia cukup port lokal 5000..5015 untuk uji node")
    finally:
        for sock in sockets:
            sock.close()


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def wait_for(predicate, timeout: float = 3.0) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.01)
    return predicate()


def test_network_sends_and_receives_json_messages():
    port = free_port()
    received: list[dict] = []
    arrived = threading.Event()

    def handler(message):
        received.append(message)
        arrived.set()

    network = Network(port, handler)
    network.start()
    try:
        assert send(port, {"type": "TX", "tx": {"amount": 4}})
        assert arrived.wait(2.0)
        assert received == [{"type": "TX", "tx": {"amount": 4}}]
    finally:
        network.stop()


def test_network_handles_unavailable_peer_without_raising():
    assert send(free_port(), {"type": "GET_CHAIN", "sender": 0}) is False


def test_network_closes_connection_without_a_complete_line():
    port = free_port()
    received: list[dict] = []
    network = Network(port, received.append)
    network.start()
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=1.0) as conn:
            conn.settimeout(3.0)
            conn.sendall(b'{"type":"TX"')
            assert conn.recv(1) == b""
        assert received == []
    finally:
        network.stop()


def test_node_requires_ports_from_the_node_id_mapping(tmp_path):
    with pytest.raises(ValueError, match="id node"):
        Node(8, 5008, [], difficulty=1, blocks_target=1,
             log_path=tmp_path / "invalid-id.jsonl")
    with pytest.raises(ValueError, match="port node"):
        Node(0, 5001, [], difficulty=1, blocks_target=1,
             log_path=tmp_path / "invalid-port.jsonl")
    with pytest.raises(ValueError, match="port peer"):
        Node(0, 5000, [6000], difficulty=1, blocks_target=1,
             log_path=tmp_path / "invalid-peer.jsonl")


def test_cli_rejects_ports_outside_the_node_mapping():
    required = ["--id", "0", "--port", "5000", "--difficulty", "1",
                "--blocks", "1", "--log", "events.jsonl"]
    mismatched_port = list(required)
    mismatched_port[3] = "5001"
    with pytest.raises(SystemExit):
        parse_args(mismatched_port)
    with pytest.raises(SystemExit):
        parse_args(required + ["--peers", "6000"])


def test_two_nodes_reach_identical_chain(tmp_path):
    ports = free_node_ports(2)
    nodes = [
        Node(ports[0] - 5000, ports[0], [ports[1]], difficulty=1, blocks_target=3,
             log_path=tmp_path / "node0.jsonl"),
        Node(ports[1] - 5000, ports[1], [ports[0]], difficulty=1, blocks_target=3,
             log_path=tmp_path / "node1.jsonl"),
    ]
    errors: list[BaseException] = []

    def run_node(node):
        try:
            node.run()
        except BaseException as exc:
            errors.append(exc)

    threads = [threading.Thread(target=run_node, args=(node,)) for node in nodes]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=10.0)

    for node in nodes:
        node.stop()
    assert not errors
    assert all(not thread.is_alive() for thread in threads)
    assert nodes[0].chain.to_list() == nodes[1].chain.to_list()
    assert len(nodes[0].chain.chain) >= 4


def test_four_subprocess_nodes_reach_identical_chain_three_times(tmp_path):
    child_script = (
        "import json, sys; "
        "from node.node import Node; "
        "node_id, port, peers = int(sys.argv[1]), int(sys.argv[2]), "
        "[int(value) for value in sys.argv[3].split(',') if value]; "
        "node = Node(node_id, port, peers, 3, 10, sys.argv[4]); "
        "node.run(); "
        "print(json.dumps(node.chain.to_list(), separators=(',', ':')))"
    )

    for repetition in range(3):
        ports = free_node_ports(4)
        processes: list[subprocess.Popen] = []
        try:
            for port in ports:
                node_id = port - 5000
                peers = [peer for peer in ports if peer != port]
                processes.append(
                    subprocess.Popen(
                        [
                            sys.executable,
                            "-c",
                            child_script,
                            str(node_id),
                            str(port),
                            ",".join(str(peer) for peer in peers),
                            str(tmp_path / f"run{repetition}_node{node_id}.jsonl"),
                        ],
                        cwd=REPO_ROOT,
                        env=os.environ.copy(),
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        text=True,
                    )
                )

            output_chains: list[list[dict]] = []
            for process in processes:
                stdout, stderr = process.communicate(timeout=60.0)
                assert process.returncode == 0, stderr
                output_chains.append(json.loads(stdout.strip().splitlines()[-1]))

            assert all(chain == output_chains[0] for chain in output_chains[1:])
            assert len(output_chains[0]) == 11
        finally:
            for process in processes:
                if process.poll() is None:
                    process.kill()
                    process.wait(timeout=5.0)


def test_node_syncs_chain_from_peer(tmp_path):
    peer_port, node_port = free_node_ports(2)

    peer = Node(peer_port - 5000, peer_port, [], difficulty=1, blocks_target=3,
                log_path=tmp_path / "peer.jsonl")
    with peer._chain_lock:
        block = peer.chain.new_block([])
        mined, _ = mine(block, peer.difficulty)
        assert mined is not None
        assert peer.chain.add_block(mined)
    peer.start()

    node = Node(node_port - 5000, node_port, [peer_port], difficulty=1, blocks_target=3,
                log_path=tmp_path / "node.jsonl")
    node.start()
    try:
        node._request_chain(peer_port)
        assert wait_for(lambda: len(node.chain.chain) == 2)
        assert node.chain.to_list() == peer.chain.to_list()
    finally:
        node.stop()
        peer.stop()


def test_node_rejects_tampered_block(tmp_path):
    node = Node(0, 5000, [], difficulty=1, blocks_target=1,
                log_path=tmp_path / "node.jsonl")
    block = Block(
        index=1,
        timestamp=1.0,
        transactions=[],
        prev_hash=node.chain.last_block.hash,
    )
    mined, _ = mine(block, 1)
    assert mined is not None
    mined.hash = "f" * 64

    node._receive_block(
        {
            "type": "NEW_BLOCK",
            "block": mined.to_dict(),
            "sender": 1,
            "sent_at": time.time(),
        }
    )

    assert len(node.chain.chain) == 1
    if (tmp_path / "node.jsonl").exists():
        events = [
            json.loads(line)
            for line in (tmp_path / "node.jsonl").read_text(encoding="utf-8").splitlines()
        ]
        assert all(event["event"] != "block_received" for event in events)
