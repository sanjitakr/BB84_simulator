import numpy as np
from qiskit import QuantumCircuit, ClassicalRegister, QuantumRegister
from qiskit_aer import AerSimulator

def run_bb84_simulator(num_bits=24, eve_enable=True):
    alice_bits=np.random.randint(2, size=num_bits).tolist()
    alice_bases=np.random.randint(2, size=num_bits).tolist()
    qr=QuantumRegister(num_bits, name="q")
    cr_eve=ClassicalRegister(num_bits, name="eve_c")
    cr_bob=ClassicalRegister(num_bits, name="bob_c")
    qc = QuantumCircuit(qr, cr_eve, cr_bob)
    for i in range(num_bits):
        if alice_bits[i]==1:
            qc.x(qr[i])
        if alice_bases[i]==1:
            qc.h(qr[i])
    if eve_enable:
        eve_bases=np.random.randint(2, size=num_bits).tolist()
        for i in range(num_bits):
            if eve_bases[i] == 1:
                qc.h(qr[i])
            qc.measure(qr[i], cr_eve[i])
            if eve_bases[i] == 1:
                qc.h(qr[i])
    bob_bases = np.random.randint(2, size=num_bits).tolist()
    for i in range(num_bits):
        if bob_bases[i] == 1:
            qc.h(qr[i])
        qc.measure(qr[i], cr_bob[i])
    backend=AerSimulator()
    job=backend.run(qc, shots=1, memory=True)
    result=job.result()
    raw_memory=result.get_memory()[0]
    bob_raw_string=raw_memory.split()[0]
    bob_bits=[int(b) for b in reversed(bob_raw_string)]
    sift_alice=[]
    sift_bob=[]
    for i in range(num_bits):
        if alice_bases[i] == bob_bases[i]:
            sift_alice.append(alice_bits[i])
            sift_bob.append(bob_bits[i])
    sample_size = min(5, len(sift_alice))
    if sample_size == 0:
        print("ERROR!! No shared bases.")
        return
    errors = 0
    for i in range(sample_size):
        if sift_alice[i]!=sift_bob[i]:
            errors += 1
    quantum_bit_error_rate = (errors / sample_size) * 100
    print(f"Alice's Sent Bits:{alice_bits}")
    print(f"Alice's Bases:{alice_bases}")
    print(f"Bob's Guess Bases:{bob_bases}")
    print(f"Bob's Measured Bits:{bob_bits}\n")
    print(f"Sifted Key (Alice): {sift_alice}")
    print(f"Sifted Key (Bob):{sift_bob}")
    print(f"Quantum Bit Error Rate (QBER): {quantum_bit_error_rate}%")

    if quantum_bit_error_rate>15:
        print("SECURITY ALERT: Eavesdropper detected! Key destroyed.")
    else:
        print("Secure Key Exchange Successful!")
        final_key=sift_alice[sample_size:]
        print(f"Final Shared Key:{final_key}")

np.random.seed(6)
run_bb84_simulator(num_bits=20, eve_enable=True)