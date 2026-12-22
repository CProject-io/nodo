# C-Project Nodes

> **Status: design proposal.** No node hardware or node software has been built yet; this document describes what we intend to build. See the [current status](https://github.com/CProject-io/LandingDocs#-current-status).

## Start here

We want to build open, solar-powered nodes that anyone can assemble and that sustain a shared network. Our first idea was to reward nodes for the energy they generate. We simulated it and found that **generation is easy to fake**, so we changed the design.

- **[See the experiments and results](experiments/README.md).** You can run them in under two minutes, with no hardware.
- **[Help us](CONTRIBUTING.md).** We need people who know electronics, solar energy, Python or distributed systems.

The rest of this page describes the proposed node.

## 1. Introduction

In traditional blockchains, block generation required enormous energy consumption, leading to high costs and significant environmental impact. C-Project explores a different approach: open-source physical nodes that generate their own renewable energy and run a dedicated operating system, which makes each one a node of C-Project's own blockchain. By using low-power devices (such as Raspberry Pi or NVIDIA Jetson) directly connected to self-managed energy generators (solar panels, wind turbines, or hydroelectric systems), the nodes are intended to be autonomous and contribute to the network’s self-sustainability. The network is also intended to create its own internal economy to finance the maintenance, development, and future expansion of the entire ecosystem.

## 2. Node Architecture

The architecture of our nodes is built upon two fundamental pillars: hardware (energy autonomy) and software (features and consensus mechanisms).

### 2.1. Hardware and Energy Autonomy

- **Low-Power Devices:**
  - **Raspberry Pi 4:** Compact and efficient devices, ideal for basic node operations.
  - **NVIDIA Jetson Nano:** Devices with higher processing capabilities for advanced tasks such as data analysis and intensive computation.

- **Renewable Energy Sources:**
  - **Photovoltaic Solar Panels:** Capture solar energy to power the nodes.
  - **Wind Turbines:** Complement solar energy in conditions of low sunlight.
  - **Hydroelectric Systems:** An alternative in areas with sufficient water resources.

- **Energy Storage and Management Systems:**
  - **High-Capacity Batteries:** Ensure continuous operation during periods of low energy generation.
  - **Charge Controllers and Monitoring Systems:** Optimize charging efficiency and provide real-time monitoring of energy production and consumption.

- **Physical Integration:**
  - Nodes must be directly connected to the energy generators, ensuring that the produced energy is used to power the node and sustain network operations.

### 2.2. Software and Functionalities

- **Substrate-Based Node Client:**
  - The software is planned as a fork of Substrate, with an established consensus mechanism that has not been selected yet.
  - Specific modules (pallets) are planned for verifiable services, energy records ([Proof of Generation](https://github.com/CProject-io/LandingDocs/blob/main/%F0%9F%93%81%20docs/PoG.md)), reward distribution, and governance.

- **Consensus and Validation Mechanism:**
  - **Transaction Aggregation:** A node or a set of nodes can collect and validate transactions, integrating them into proposed blocks.
  - **Automatic Block Generation:** Blocks are automatically generated at discrete time intervals, ensuring a steady and predictable flow of blocks, independent of the transaction validation process.
  - **Reward Distribution:**  
    - Nodes would be paid mainly for services the network can verify, such as storage, computation and guaranteed bandwidth.  
    - Plausible renewable generation could add a small extra, with a cap per node. It gives no votes and no right to validate blocks.

## 3. Services and Scalability

- **Storage and Computation:**  
  Nodes are designed to scale by offering low-cost data storage services and the capability to perform computational tasks directly on the blockchain.

- **Secure Interconnection:**  
  Secure communication between nodes is ensured through protocols based on libp2p and other security standards.

- **Network Interconnection Layer & Free Access Infrastructure:**  
  In addition to the above services, we envision the development of a network interconnection layer that enables the blockchain to provide its own free-access communication infrastructure. This layer would be implemented using mesh networking and long-range communication technologies (e.g., LoRa and extended Wi-Fi), integrated into each node.
  - **Objectives:**  
    - Facilitate direct, secure communication between nodes even in areas with limited connectivity.  
    - Provide decentralized and free access to the network, allowing any user to connect and consume services without relying on centralized providers.  
    - Enhance additional services, such as distributed storage and computation, through a robust infrastructure similar to a WAN or an open-access Internet.
  - **Benefits:**  
    - Increases the autonomy and resilience of the ecosystem.  
    - Facilitates expansion and adoption as the network itself becomes a decentralized communication medium.  
    - Reinforces the vision of a sustainable and self-sufficient ecosystem.

> See [Node OS & Parallel Network](https://github.com/CProject-io/LandingDocs/blob/main/%F0%9F%93%81%20docs/os-and-parallel-network.md) in LandingDocs for how this software stack is packaged as a single purpose-built OS image, and for what is actually free versus token-metered on this network.

## 4. Conclusion

The node architecture proposed by C-Project integrates renewable energy generation with transaction validation and automatic block creation. The goal is an internal economy that finances maintenance and development, with possible future expansion into storage, computation, and interconnection.

---

The next step is to test these ideas with a working prototype. See the [experiments](experiments/README.md) and [how to help](CONTRIBUTING.md).
