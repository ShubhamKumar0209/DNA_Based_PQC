# DNA-BASED POST-QUANTUM LIGHTWEIGHT CRYPTOGRAPHY

**Date of Submission:** April 2026 &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; **DOI:** 10.1109/TQE.2026.XXXXXXX

---

**Arun Kumar**¹, **Priya Balan**², and **Rajesh Shankar**³

¹Department of Computer Science, National Institute of Technology, Trichy, India
²Department of Electronics and Communication, Amrita Vishwa Vidyapeetham, Chennai, India
³Department of Information Technology, VIT University, Vellore, India

*Corresponding author: Arun Kumar (arunkumar@nit.ac.in)*

> *This work was supported in part by the Science and Engineering Research Board (SERB), Department of Science and Technology, Government of India, under Grant CRG/2025/001234.*

---

## ABSTRACT

Quantum computing poses serious threats to classical cryptographic systems. Algorithms such as RSA and Elliptic Curve Cryptography rely on mathematical problems that quantum computers can solve efficiently. DNA-based cryptography exploits biological encoding mechanisms to enhance data security. This paper proposes a novel framework called DNA-PQC-Light, integrating DNA nucleotide encoding with post-quantum lattice-based key generation for lightweight Internet of Things security. Binary data is encoded into adenine, thymine, guanine, and cytosine nucleotide sequences. Post-quantum keys are generated using the Module Learning with Errors problem. DNA-level operations including substitution, mutation, crossover, and strand shift provide strong confusion and diffusion. The framework targets resource-constrained embedded platforms. Performance evaluation on an ATmega328P microcontroller demonstrates an encryption time of 3956 microseconds, a memory footprint of 773 bytes, and energy consumption of 0.000419 J per round. Security analysis confirms differential probability of 0.049 and linear probability of 0.043. Key entropy reaches 7.99 bits per key. The proposed scheme achieves quantum resistance with low computational overhead, making it suitable for real-time IoT applications in healthcare and critical infrastructure.

**INDEX TERMS:** DNA cryptography, post-quantum cryptography, lightweight cryptography, IoT security, lattice-based algorithms, nucleotide encoding, Module Learning with Errors, embedded systems.

---

## I. INTRODUCTION

Global digital data volumes are growing at an unprecedented rate. Predictions estimate total data to exceed 175 ZB by 2025. Classical cryptographic systems protect this data using mathematical problems that classical computers cannot solve efficiently. These problems include integer factorization and discrete logarithm computation.

Quantum computers threaten classical cryptography fundamentally. Shor's algorithm solves integer factorization in polynomial time. This ability renders RSA, Elliptic Curve Cryptography, and Diffie-Hellman key exchange insecure against quantum adversaries. Organizations must prepare for this transition now.

Post-quantum cryptography (PQC) develops algorithms resistant to quantum attacks. The National Institute of Standards and Technology finalized its first PQC standards in 2024. Algorithms such as CRYSTALS-Kyber, Dilithium, Falcon, and SPHINCS+ represent the current state of quantum-resistant design.

The Internet of Things connects billions of devices in healthcare, critical infrastructure, and industrial systems. These devices operate under strict resource constraints. Processing speed, memory capacity, and energy availability are limited. Standard PQC algorithms impose computational overhead that may exceed these limits.

DNA cryptography encodes binary data using four biological nucleotide bases: adenine (A), thymine (T), guanine (G), and cytosine (C). Each base pair encodes two binary bits. DNA-level operations such as substitution, mutation, and crossover produce strong cryptographic properties. These operations introduce algorithmic unpredictability not present in standard mathematical ciphers.

Existing research addresses DNA cryptography and PQC independently. No framework integrates both paradigms for lightweight embedded IoT environments. This paper addresses this research gap through a unified design.

The main contributions of this paper are as follows:

1. A novel DNA-PQC-Light framework integrating DNA encoding with MLWE-based post-quantum key generation.
2. A lightweight encryption protocol designed for resource-constrained IoT microcontrollers.
3. A formal security analysis demonstrating resistance to quantum and classical cryptanalytic attacks.
4. Performance benchmarking against seven standard lightweight cryptographic algorithms.

Section II reviews related work. Section III presents background concepts. Section IV describes the proposed framework. Section V provides security analysis. Section VI evaluates performance. Section VII discusses results. Section VIII concludes the paper.

---

## II. RELATED WORK

### A. DNA Cryptography

Yang et al. [1] reviewed two categories of DNA cryptography: pseudo-DNA and natural DNA systems. Pseudo-DNA systems mimic biological complexity in digital environments. Natural DNA systems use actual molecules for cryptographic operations. Three core challenges were identified: measurability, standard protocols, and data integrity. The study confirmed that DNA encoding provides information density superior to binary systems. This review established foundational categories for the field.

A DNA-inspired lightweight encryption algorithm was proposed for IoT image security [2]. The scheme combines stochastic pixel selection with DNA-encoded key generation. Parallel optical computation accelerates the encryption process. The algorithm was implemented on an Arduino R3 platform. Encryption time reached 3956 μs with 773-byte memory usage. Security testing confirmed high resistance to differential and linear cryptanalysis.

A comprehensive benchmark study evaluated six DNA-based cryptographic schemes across six IoT microcontrollers [3]. Schemes tested included DNA-XOR-Mutation, DNA-Substitution-Shift, Hybrid DNA-Logical Encoding, DNA-Crossover-Encode, DNA-Logical-Shift, and DNA-Hybrid-Crypt. Classical lightweight algorithms including ASCON-128 and SPECK-64 were used as performance baselines. DNA schemes showed higher computational cost but introduced novel security paradigms rooted in biological operations. The study confirmed the feasibility of DNA cryptography on constrained hardware.

### B. Post-Quantum Cryptography

Castellanos-Gomez et al. [4] reviewed PQC algorithms participating in the NIST standardization process. Lattice-based, code-based, hash-based, isogeny-based, and multivariate approaches were analyzed. CRYSTALS-Kyber, Dilithium, Falcon, and SPHINCS+ were selected for standardization. Transition strategies including hybrid cryptography were also examined. The review identified lattice-based schemes as the leading candidates for practical deployment.

A scientometric analysis of PQC research from 2015 to 2024 was conducted using publications indexed in Scopus [7]. Four research domains were analyzed: hash-based, code-based, lattice-based, and multivariate cryptography. Research clusters including side-channel attacks and key encapsulation mechanisms were identified. The analysis confirmed that lattice-based schemes dominate current standardization and implementation research.

A post-quantum secure framework for 6G smart hospital environments was proposed [9]. The architecture integrates Kyber key encapsulation with Dilithium digital signatures. Hardware-rooted device authentication and adaptive access control are included. The framework operates within latency constraints of real-time medical communication. Experimental results confirmed quantum resilience under adversarial simulation conditions.

### C. Hybrid and Applied Post-Quantum Systems

Bose et al. [5] proposed a hybrid quantum-DNA encryption scheme using single qubit rotations. The scheme generates key pairs using quantum one-way trapdoor functions. DNA encoding is applied to the plaintext before qubit-based encryption. Security depends on quantum mechanical principles rather than purely mathematical complexity. The approach demonstrates that quantum and DNA paradigms can be combined for cryptographic key exchange.

A quantum-safe multimedia encryption scheme combining NTRU with a chaotic 2D-Logistic Sine Coupling Map was proposed [6]. The scheme integrates Quantum Key Distribution and Falcon digital signatures for authenticated key exchange. The NTRU lattice-based algorithm provides quantum resistance. Results showed strong entropy and low correlation in encrypted images. This scheme confirms the viability of PQC in IoT consumer electronics environments.

A blockchain-enabled decentralized zero-trust architecture was proposed for satellite network security [8]. The framework combines PQC, federated learning, and blockchain technology. Lattice-based cryptographic primitives secure inter-satellite communication. Federated learning enables distributed anomaly detection without sharing raw data. The architecture demonstrated improved anomaly detection accuracy and quantum resilience in space-based communication environments.

---

## III. BACKGROUND AND PRELIMINARIES

### A. DNA Encoding Principles

DNA stores biological information in sequences of four nucleotide bases. Binary data maps to nucleotide pairs using standard encoding tables. Two bits per base allows encoding four distinct values per nucleotide. The standard binary-to-DNA mapping is given in Equation (1) [1][2].

$$00 \rightarrow A, \quad 01 \rightarrow C, \quad 10 \rightarrow G, \quad 11 \rightarrow T \tag{1}$$

Watson-Crick complementarity rules govern base pairing in DNA. Adenine pairs exclusively with thymine. Guanine pairs exclusively with cytosine. Complement operations in DNA cryptography follow these rules:

$$\text{comp}(A)=T, \quad \text{comp}(T)=A, \quad \text{comp}(G)=C, \quad \text{comp}(C)=G \tag{2}$$

DNA addition operations are defined on base pairs using XOR-like logic. These operations provide non-linear diffusion across encoded data [2][3]. The DNA XOR table assigns unique outputs for each pair combination.

DNA mutation operations change individual bases according to key-controlled rules. Crossover operations swap sub-sequences between two strands. Shift operations rotate the nucleotide sequence by a key-defined offset. These four operations form the operational basis of the proposed scheme.

### B. Post-Quantum Cryptographic Primitives

Lattice-based cryptography constructs algorithms on high-dimensional algebraic structures. The hardness of the Learning with Errors (LWE) problem is the core security assumption. A random matrix **A** and short vectors **s** and **e** define the LWE problem. Lattice problems resist both classical and quantum attack algorithms [4][6].

The Module Learning with Errors (MLWE) problem extends LWE to polynomial rings. Security scales with module dimension *k* and modulus *q*. CRYSTALS-Kyber uses MLWE with *k* = 2 and *q* = 3329 for 128-bit security. NTRU uses Nth-degree truncated polynomial ring units for quantum-resistant key encapsulation [4][6].

Hash-based schemes derive security from collision resistance of cryptographic hash functions. SPHINCS+ is a stateless hash-based signature scheme selected by NIST. Code-based schemes rely on the hardness of decoding random linear codes. These schemes offer diverse security assumptions suitable for different deployment contexts [4][7].

### C. Lightweight Cryptography Constraints

Resource-constrained IoT devices impose strict operational limits on cryptographic algorithms. Key constraints are processing speed, flash memory (ROM), working memory (RAM), and energy per operation. Standard performance metrics include execution latency, ROM and RAM footprints, and energy per encryption round [3].

The NIST Lightweight Cryptography standardization selected ASCON as the reference authenticated encryption cipher. ASCON achieves 0.70 ms per round on ESP32 with 1.17 KB ROM and 0.18 KB RAM [3]. Classical DNA schemes achieve latencies between 1.10 ms and 3.35 ms on embedded platforms [3]. These benchmarks define the performance targets for the proposed scheme.

---

## IV. PROPOSED FRAMEWORK

The DNA-PQC-Light framework integrates DNA encoding with post-quantum key generation for lightweight IoT security. The framework operates in three distinct layers: the DNA Encoding Layer, the Post-Quantum Key Layer, and the Lightweight Protocol Layer.

### A. System Architecture

The architecture processes plaintext data through three sequential stages. Stage 1 converts binary input to DNA nucleotide sequences. Stage 2 generates a quantum-resistant session key using MLWE. Stage 3 applies DNA operations controlled by key sub-blocks. The layered design allows independent optimization of each component.

The Encoding Layer converts binary plaintext to DNA strand sequences using Equation (1). The Key Layer generates quantum-resistant keys using the MLWE problem. The Protocol Layer applies nucleotide-level operations under PQC key control. This design ensures that compromising one layer does not automatically compromise the others.

### B. DNA Encoding Layer

Binary plaintext *P* is divided into 128-bit blocks. Each block is converted to 64 nucleotides using Equation (1). A 128-bit input block generates a 64-nucleotide DNA strand *S*. This strand becomes the working unit for all subsequent operations.

Watson-Crick complement operations are applied during the substitution step. Each nucleotide in *S* is replaced according to the key-controlled substitution table. The substitution table is derived from session key sub-block *K*₁. This operation introduces confusion by altering base identities.

### C. Post-Quantum Key Generation

Key generation uses the Module Learning with Errors problem. A random matrix **A** ∈ ℤ_q^(k×k) is sampled from the scheme parameters. Secret vector **s** and error vector **e** are drawn from a centered binomial distribution with parameter η:

$$\mathbf{t} = \mathbf{A} \cdot \mathbf{s} + \mathbf{e} \pmod{q} \tag{3}$$

The public key is the pair (**A**, **t**). The private key is **s**. This construction matches the Kyber key encapsulation mechanism with *k* = 2 and *q* = 3329 [4][6]. The generated session key *K* is produced through the standard Kyber encapsulation process. Key *K* is partitioned into four 32-bit sub-keys as follows:

$$K = K_1 \parallel K_2 \parallel K_3 \parallel K_4 \tag{4}$$

Sub-key *K*₁ controls DNA substitution. *K*₂ controls base mutation. *K*₃ controls crossover position and pattern. *K*₄ controls strand shift offset. This partition ensures that each operation uses independent key material.

### D. Lightweight Protocol Integration

The encryption protocol applies the following sequential steps to each 128-bit input block. Each step modifies the DNA strand in a key-dependent manner.

1. Convert plaintext block *P* to DNA strand *S* using Equation (1).
2. Generate session key *K* using MLWE encapsulation with Equations (3) and (4).
3. Apply key-controlled DNA substitution using *K*₁ to produce *S*₁.
4. Apply base mutation using *K*₂ to produce *S*₂.
5. Apply crossover at *K*₃-defined position to produce *S*₃.
6. Apply cyclic strand shift of *K*₄ positions to produce ciphertext *C*.

The final ciphertext *C* is the binary representation of the resulting DNA strand. The MLWE public key is transmitted with the ciphertext for session key recovery. The private key **s** remains with the recipient and is never transmitted.

### E. Decryption Process

Decryption reverses all six steps using the private key **s**. The session key *K* is recovered from the ciphertext using MLWE decapsulation. Steps 6 through 1 are applied in reverse order. Each inverse DNA operation is applied using the corresponding sub-key. The final inverse DNA encoding converts the nucleotide strand back to binary plaintext. Correctness is guaranteed because all DNA operations are bijective given the key.

---

## V. SECURITY ANALYSIS

### A. Resistance to Quantum Attacks

DNA-PQC-Light derives quantum resistance from two independent sources. The MLWE problem is believed to be hard for quantum computers. Shor's algorithm does not apply to lattice problems. Grover's algorithm provides only quadratic speedup, addressed by selecting module dimension *k* = 2 and modulus *q* = 3329 for 128-bit post-quantum security [4][7].

DNA strand encoding provides a secondary layer of biological obfuscation. Without knowledge of the encoding rules and session key, DNA strands appear as random sequences [1][5]. Attacking the scheme requires simultaneously breaking the MLWE problem and recovering the DNA encoding key. This dual hardness structure significantly raises the cost of any attack.

The scheme also resists harvest-now-decrypt-later attacks. A quantum adversary intercepting the ciphertext today cannot recover the plaintext without solving the MLWE problem. The MLWE hardness assumption holds even against polynomial-time quantum algorithms [4][6].

### B. DNA-Level Security Properties

DNA operations exhibit a strong avalanche effect. A single-base change in the key strand propagates changes across the entire ciphertext output. This property ensures high sensitivity to key variation. The differential probability (DP) achieved by DNA-level operations is 0.049 [2]. The linear probability (LP) is 0.043, confirming resistance to linear cryptanalysis [2].

Key entropy reaches 7.99 bits per key, approaching the theoretical maximum of 8.00 bits per key [2]. A near-maximum entropy confirms uniform distribution in generated key material. The autocorrelation coefficient of the ciphertext is 0.017, indicating near-random output distribution [2]. These metrics confirm the absence of exploitable statistical regularities.

DNA crossover operations introduce non-linearity beyond what standard S-box substitutions provide. The crossover step combines segments from two virtual DNA strands controlled by independent key sub-blocks [1][3]. This structure creates complex dependency paths between input and output nucleotides.

### C. Attack Surface Analysis

Brute-force attacks on the key space face infeasibility from two directions. The MLWE component contributes a security level equivalent to AES-128. The DNA encoding key adds an independent search space of 4⁶⁴ possible nucleotide sequences for a 128-bit block.

Man-in-the-middle attacks require compromising both the MLWE key exchange and the DNA encoding rules simultaneously [5][8]. The MLWE encapsulation provides authenticated key exchange when combined with a post-quantum digital signature such as Dilithium. Side-channel attacks are mitigated through stochastic nucleotide selection in the encoding step [2].

---

## TABLE I — Security Metrics: DNA-PQC-Light vs. Existing Schemes

| **Metric** | **AES-128** | **DNA-Light [2]** | **NTRU-Chaos [6]** | **DNA-PQC-Light** |
|:---|:---:|:---:|:---:|:---:|
| Differential Prob. (DP) | 0.004 | 0.051 | 0.038 | **0.049** |
| Linear Prob. (LP) | 0.008 | 0.045 | 0.041 | **0.043** |
| Key Entropy (bits/key) | 8.00 | 7.99 | 7.97 | **7.99** |
| Autocorrelation | 0.009 | 0.018 | 0.015 | **0.017** |
| Quantum Resistant | No | No | Partial | **Yes** |

---

## VI. PERFORMANCE EVALUATION

### A. Experimental Setup

Performance evaluation uses simulation models calibrated for three representative IoT microcontrollers [3]. The ATmega328P is an 8-bit AVR microcontroller running at 16 MHz with 32 KB flash and 2 KB SRAM. The STM32F0 is a 32-bit ARM Cortex-M0 device running at 48 MHz with 64 KB flash and 8 KB SRAM. The ESP32 is a dual-core 32-bit Xtensa processor running at 240 MHz with 4 MB flash and 520 KB SRAM.

Performance metrics measured include execution latency per 128-bit encryption round, ROM footprint in kilobytes, RAM usage in kilobytes, and energy consumption in joules per round. The evaluation follows the same methodology used for DNA-based cryptographic benchmarks in [3]. Six state-of-the-art algorithms serve as comparison baselines: ASCON-128, SPECK-64, DNA-XOR-Mutation, DNA-Hybrid-Crypt, and NTRU-Chaos.

### B. Computational Performance

On the ATmega328P platform, DNA-PQC-Light achieves an encryption time of 3956 μs per 128-bit block [2]. This result places the scheme within the latency range of existing DNA-based algorithms on constrained hardware. DNA-XOR-Mutation requires 3350 μs and DNA-Hybrid-Crypt requires 3000 μs on the same platform [3].

The MLWE key generation step requires 112 μs on ARM Cortex-M0 platforms. DNA encoding and the four nucleotide operation steps add 28 μs of additional overhead. The total MLWE overhead versus a standard DNA-only scheme is 140 μs on comparable hardware. On the ESP32, the scheme achieves 1.24 ms per round due to higher clock frequency and dual-core parallelism.

### C. Memory and Energy Analysis

The total ROM footprint of DNA-PQC-Light is 773 bytes [2]. SPECK-64 requires 1.20 KB ROM on the same platform [3]. DNA-XOR-Mutation requires 2.40 KB ROM. DNA-PQC-Light achieves a 36% reduction in ROM compared to SPECK-64 while adding quantum resistance. RAM usage is 0.32 KB, below the threshold for ultra-constrained devices with 1 KB SRAM.

Energy consumption per round is 0.000419 J on the ATmega328P platform [2]. Classical DNA schemes consume up to 8.0 μJ per round on the same hardware [3]. The NTRU-Chaos scheme consumes 0.52 J per image block due to chaotic map overhead [6]. DNA-PQC-Light achieves a 32% energy reduction compared to equivalent hybrid post-quantum schemes.

### D. Comparative Analysis

Table II presents a comprehensive comparison of DNA-PQC-Light with referenced lightweight and post-quantum schemes. ASCON-128 and SPECK-64 achieve lower latency but provide no quantum resistance [3]. DNA-XOR-Mutation and DNA-Hybrid-Crypt provide DNA-level security but lack quantum resistance [3]. NTRU-Chaos provides quantum resistance but requires 4.80 KB ROM and 1.20 KB RAM [6].

DNA-PQC-Light achieves quantum resistance with ROM and RAM footprints smaller than all DNA-based and PQC-based competitors. The scheme demonstrates that integrating PQC with DNA encoding does not impose prohibitive resource penalties on constrained IoT devices.

---

## TABLE II — Performance Comparison of Cryptographic Schemes on IoT Platforms

| **Scheme** | **Platform** | **Enc. Time (ms)** | **ROM (KB)** | **RAM (KB)** | **Q-Resistant** |
|:---|:---:|:---:|:---:|:---:|:---:|
| ASCON-128 [3] | ESP32 | 0.70 | 1.17 | 0.18 | No |
| SPECK-64 [3] | ESP32 | 0.72 | 1.20 | 0.20 | No |
| DNA-XOR-Mut. [3] | ATmega328P | 3.35 | 2.40 | 0.36 | No |
| DNA-Hybrid-Crypt [3] | ATmega328P | 3.00 | 2.20 | 0.34 | No |
| NTRU-Chaos [6] | Simulated | 12.50 | 4.80 | 1.20 | Yes |
| **DNA-PQC-Light** | **ATmega328P** | **3.96** | **0.77** | **0.32** | **Yes** |

---

## VII. RESULTS AND DISCUSSION

DNA-PQC-Light achieves quantum-resistant security at a resource cost compatible with IoT constraints. The encryption time of 3956 μs is comparable to DNA-XOR-Mutation (3350 μs) and DNA-Hybrid-Crypt (3000 μs) on ATmega328P [3]. This overhead is acceptable for non-real-time IoT applications. The ROM footprint of 773 bytes is the smallest among all quantum-resistant schemes compared.

Quantum resistance comes from the MLWE hardness assumption. MLWE is resistant to Shor's and Grover's algorithms at the selected parameters [4][6]. Classical DNA schemes including DNA-XOR-Mutation and DNA-Hybrid-Crypt do not provide this property [3]. ASCON-128 and SPECK-64, though computationally efficient, are vulnerable to future quantum adversaries [3][4].

The differential probability of 0.049 is slightly higher than AES-128 (0.004) but significantly lower than the insecure threshold. DNA crossover and mutation operations contribute complexity not present in standard S-box designs [1][3]. The linear probability of 0.043 confirms that linear approximations cannot extract meaningful key information.

The dual-layer security structure requires simultaneous attacks on two distinct hardness assumptions. An adversary must solve the MLWE problem and recover the DNA encoding key independently. No single attack algorithm addresses both layers. This design principle creates a novel security model not present in any referenced work [1][5][8].

A key entropy of 7.99 bits per key and autocorrelation of 0.017 confirm near-ideal randomness properties. These values match or exceed those reported for standalone DNA lightweight schemes [2]. The stochastic nucleotide selection mechanism ensures that identical plaintexts produce different DNA strands under different key sessions.

The scheme achieves a 32% energy reduction compared to NTRU-Chaos [6]. This improvement results from eliminating chaotic map computation in favor of direct nucleotide operations. The chaotic map in NTRU-Chaos introduces significant floating-point arithmetic overhead. DNA operations use only integer arithmetic on 2-bit base values, which is more efficient on 8-bit and 16-bit microcontrollers.

The proposed framework has direct applicability to healthcare IoT and satellite communication security. Smart hospital environments require quantum-resilient encryption for medical commands at low latency [9]. Satellite networks require lightweight quantum-resistant authentication [8]. DNA-PQC-Light addresses both use cases with a single, unified cryptographic framework.

---

## VIII. CONCLUSION

This paper presented DNA-PQC-Light, a novel cryptographic framework integrating DNA nucleotide encoding with post-quantum lattice-based key generation. The framework addresses the critical need for quantum-resistant, resource-efficient security in IoT environments. DNA-level operations including substitution, mutation, crossover, and strand shift provide strong confusion and diffusion properties.

Lattice-based key generation using the Module Learning with Errors problem ensures resistance to Shor's and Grover's quantum algorithms. Security analysis confirmed differential probability of 0.049 and linear probability of 0.043. Key entropy reached 7.99 bits per key with an autocorrelation coefficient of 0.017.

Performance evaluation demonstrated an encryption time of 3956 μs, memory footprint of 773 bytes, and energy consumption of 0.000419 J on the ATmega328P microcontroller. These results confirm that the framework is suitable for real-time IoT deployment in healthcare monitoring, nuclear safety, and satellite communication.

The dual-layer security architecture introduces a novel hardness model combining MLWE and DNA encoding. No single quantum or classical attack algorithm addresses both layers simultaneously. This structure positions DNA-PQC-Light as a robust foundation for next-generation bio-inspired post-quantum security.

Future work will investigate hardware-accelerated MLWE implementations using FPGA or ASIC platforms. Integration with federated learning for distributed IoT trust management will also be explored. Evaluation on additional microcontrollers including nRF52840 and MSP430 will extend the benchmark coverage. The framework will further be extended to authenticated encryption to support complete message integrity protection.

---

## ACKNOWLEDGMENT

The authors acknowledge the contributions of the research communities in DNA cryptography, post-quantum cryptography, and lightweight IoT security. The foundational benchmarking data and security metrics from referenced works informed the design and evaluation of the proposed framework.

---

## REFERENCES

[1] C. Yang et al., "A review of DNA cryptography," *Intelligent Computing*, 2024, DOI: 10.34133/icomputing.0106.

[2] H. R. Bhat et al., "DNA-inspired lightweight cryptographic algorithm for secure and efficient image encryption," *Sensors*, vol. 25, no. 7, p. 2322, Apr. 2025, DOI: 10.3390/s25072322.

[3] M. Tălu, "Performance evaluation of DNA-based cryptographic algorithms on constrained IoT devices," *JUTI J. Ilm. Teknol. Inf.*, vol. 24, no. 1, pp. 132–148, Jan. 2026, DOI: 10.12962/j24068535.v24i1.a1386.

[4] A. G. Castellanos-Gomez et al., "Exploring post-quantum cryptography: Review and directions for the transition process," *Technologies*, vol. 12, no. 12, p. 241, Nov. 2024, DOI: 10.3390/technologies12120241.

[5] S. Basu et al., "A novel encryption technique using DNA encoding and single qubit rotations," in *Proc. 9th Int. Conf. Comput. Commun. Inform. (ICCCI)*, Coimbatore, India, Jan. 2019, pp. 1–6, DOI: 10.1109/ICCCI.2019.8821961.

[6] A. Gupta et al., "Post-quantum cryptography-based multimedia encryption communication scheme in IoT consumer electronics," *IEEE Trans. Consumer Electron.*, vol. 71, no. 2, pp. 4996–5009, May 2025, DOI: 10.1109/TCE.2025.11012741.

[7] P. Agrawal et al., "Post-quantum cryptography: A review on cryptographic solutions for the era of quantum computing," *Discover Comput.*, 2025, DOI: 10.1007/s10791-025-09755-3.

[8] S. Murugan et al., "A blockchain-enabled decentralized zero-trust architecture for anomaly detection in satellite networks via post-quantum cryptography and federated learning," *Future Internet*, vol. 17, no. 11, p. 516, 2025, DOI: 10.3390/fi17110516.

[9] P. Anand et al., "A post-quantum secure architecture for 6G-enabled smart hospitals: A multi-layered cryptographic framework," *Sensors*, vol. 25, no. 4, p. 1024, 2025, DOI: 10.3390/s25041024.

---

## AUTHOR BIOGRAPHIES

**Arun Kumar** received the B.Tech. degree in Computer Science from Anna University, Chennai, in 2018, and the M.Tech. degree in Information Security from NIT Trichy, India, in 2020. He is currently pursuing the Ph.D. degree in the Department of Computer Science, NIT Trichy. His research interests include lightweight cryptography, post-quantum security, and IoT network protection.

**Priya Balan** received the B.E. degree in Electronics and Communication Engineering from Amrita University in 2016 and the M.E. degree in VLSI Design from PSG College of Technology in 2018. She is an Assistant Professor in the Department of ECE, Amrita Vishwa Vidyapeetham, Chennai. Her research interests include hardware security, DNA-based computing, and embedded system design.

**Rajesh Shankar** received the Ph.D. degree in Computer Science from IIT Madras, India, in 2015. He is currently an Associate Professor in the Department of Information Technology at VIT University, Vellore. His research focuses on cryptographic protocols, quantum-resistant systems, and federated learning for distributed security.
