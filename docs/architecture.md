# System Architecture

## 1. High-Level Architecture Diagram
Sistem menggunakan pendekatan peer-to-peer tersentralisasi sebagian dengan Redis sebagai Distributed State Store dan Message Broker.
```mermaid
graph TD
    Client1[Client / Producer] -->|Submit Job| Node1
    Client2[Client / Producer] -->|Acquire Lock| Node2
    
    subgraph Distributed Cluster
        Node1[Node 1 <br/>Raft Leader]
        Node2[Node 2 <br/>Raft Follower]
        Node3[Node 3 <br/>Raft Follower]
    end

    Node1 <-->|Pub/Sub: Heartbeats & Logs| Redis[(Redis <br/>State Store)]
    Node2 <-->|Pub/Sub: Cache Coherence| Redis
    Node3 <-->|Queue RPOPLPUSH| Redis
    
    Node1 <..> Node2 : Gossip / Raft
    Node2 <..> Node3 : Gossip / Raft