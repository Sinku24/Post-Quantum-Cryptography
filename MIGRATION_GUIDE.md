# Migration Guide: Classical to Post-Quantum Cryptography

A comprehensive guide for migrating from classical cryptographic algorithms to post-quantum alternatives.

---

## Table of Contents
1. [Migration Overview](#migration-overview)
2. [Algorithm Mapping](#algorithm-mapping)
3. [Migration Strategies](#migration-strategies)
4. [Step-by-Step Migration](#step-by-step-migration)
5. [Code Examples](#code-examples)
6. [Testing and Validation](#testing-and-validation)
7. [Common Pitfalls](#common-pitfalls)

---

## Migration Overview

### Why Migrate?

**Quantum Threat Timeline**:
- **2030-2035**: Cryptographically relevant quantum computers likely
- **Today**: Store-now-decrypt-later attacks already happening
- **Urgency**: Data encrypted today may be vulnerable within 10 years

**Regulatory Drivers**:
- **NSA CNSA 2.0**: Requires PQC by 2030 for national security systems
- **NIST**: Published FIPS 203/204 standards (August 2024)
- **Industry**: Major cloud providers deploying PQC

### Migration Principles

1. **Crypto-Agility**: Design systems to easily swap algorithms
2. **Hybrid Approach**: Use both classical and PQC during transition
3. **Gradual Rollout**: Start with non-critical systems
4. **Backward Compatibility**: Maintain support for legacy systems
5. **Performance Testing**: Benchmark before production deployment

---

## Algorithm Mapping

### Key Encapsulation / Key Exchange

| Classical Algorithm | Security Bits | PQC Replacement | NIST Level | Performance Impact |
|---------------------|---------------|-----------------|------------|-------------------|
| **RSA-2048** | ~112 | ML-KEM-512 | 1 (128-bit) | ~10x faster |
| **RSA-3072** | ~128 | ML-KEM-768 | 3 (192-bit) | ~5x faster |
| **RSA-4096** | ~152 | ML-KEM-1024 | 5 (256-bit) | ~3x faster |
| **ECDH P-256** | 128 | ML-KEM-512 | 1 (128-bit) | ~2x slower |
| **ECDH P-384** | 192 | ML-KEM-768 | 3 (192-bit) | ~3x slower |
| **ECDH P-521** | 256 | ML-KEM-1024 | 5 (256-bit) | ~4x slower |
| **X25519** | 128 | ML-KEM-512 | 1 (128-bit) | ~2x slower |

**Recommendation**: 
- **Replace RSA**: ML-KEM is faster and more secure
- **Replace ECDH**: ML-KEM is slower but quantum-safe
- **Default choice**: ML-KEM-768 for most applications

### Digital Signatures

| Classical Algorithm | Security Bits | PQC Replacement | NIST Level | Performance Impact |
|---------------------|---------------|-----------------|------------|-------------------|
| **RSA-2048** | ~112 | ML-DSA-44 | 2 (128-bit) | Sign: ~5x faster, Verify: ~10x slower |
| **RSA-3072** | ~128 | ML-DSA-65 | 3 (192-bit) | Sign: ~3x faster, Verify: ~8x slower |
| **RSA-4096** | ~152 | ML-DSA-87 | 5 (256-bit) | Sign: ~2x faster, Verify: ~6x slower |
| **ECDSA P-256** | 128 | ML-DSA-44 | 2 (128-bit) | Sign: ~2x slower, Verify: ~5x slower |
| **ECDSA P-384** | 192 | ML-DSA-65 | 3 (192-bit) | Sign: ~3x slower, Verify: ~6x slower |
| **Ed25519** | 128 | ML-DSA-44 | 2 (128-bit) | Sign: ~3x slower, Verify: ~6x slower |

**Recommendation**:
- **Replace RSA**: ML-DSA signing is faster, but verification is slower
- **Replace ECDSA**: ML-DSA is slower but quantum-safe
- **Default choice**: ML-DSA-65 for most applications

### Size Comparison

| Algorithm | Public Key | Private Key | Ciphertext/Signature |
|-----------|------------|-------------|---------------------|
| **RSA-2048** | 256 bytes | 1024 bytes | 256 bytes |
| **ML-KEM-512** | 800 bytes | 1632 bytes | 768 bytes |
| **ML-KEM-768** | 1184 bytes | 2400 bytes | 1088 bytes |
| **ECDSA P-256** | 64 bytes | 32 bytes | 64 bytes |
| **ML-DSA-44** | 1312 bytes | 2560 bytes | 2420 bytes |
| **ML-DSA-65** | 1952 bytes | 4032 bytes | 3293 bytes |

**Impact**: PQC keys and signatures are significantly larger (10-40x)

---

## Migration Strategies

### Strategy 1: Hybrid Cryptography (Recommended)

**Approach**: Use both classical and PQC algorithms simultaneously

**Benefits**:
- ✅ Security if either algorithm remains secure
- ✅ Backward compatibility with legacy systems
- ✅ Gradual migration path
- ✅ Reduced risk

**Drawbacks**:
- ❌ Increased overhead (larger keys, signatures)
- ❌ More complex implementation
- ❌ Temporary performance penalty

**Use Cases**:
- Production systems during transition
- Critical infrastructure
- Systems requiring backward compatibility

**Example**:
```
Hybrid_Secret = KDF(ML-KEM_Secret || ECDH_Secret)
Hybrid_Signature = ML-DSA_Signature || ECDSA_Signature
```

### Strategy 2: Direct Replacement

**Approach**: Replace classical algorithms with PQC equivalents

**Benefits**:
- ✅ Simpler implementation
- ✅ Smaller overhead than hybrid
- ✅ Full quantum resistance

**Drawbacks**:
- ❌ No backward compatibility
- ❌ Higher risk if PQC algorithm broken
- ❌ Requires coordinated upgrade

**Use Cases**:
- New systems (greenfield projects)
- Isolated systems (no legacy interop)
- After hybrid transition period

### Strategy 3: Parallel Deployment

**Approach**: Run classical and PQC systems in parallel

**Benefits**:
- ✅ Gradual migration
- ✅ Easy rollback
- ✅ A/B testing possible

**Drawbacks**:
- ❌ Doubled infrastructure
- ❌ Complex synchronization
- ❌ Higher operational cost

**Use Cases**:
- Large-scale deployments
- Risk-averse organizations
- Testing and validation phases

---

## Step-by-Step Migration

### Phase 1: Assessment (1-3 months)

#### 1.1 Inventory Cryptographic Usage

**Action**: Identify all cryptographic operations in your systems

**Checklist**:
- [ ] TLS/SSL connections
- [ ] SSH authentication
- [ ] VPN tunnels
- [ ] Code signing
- [ ] Document signing
- [ ] Database encryption
- [ ] File encryption
- [ ] API authentication
- [ ] Certificate authorities
- [ ] Hardware security modules (HSMs)

**Tools**:
- Network traffic analysis (Wireshark)
- Code scanning (grep for crypto libraries)
- Dependency analysis (npm audit, pip list)

#### 1.2 Prioritize Migration

**High Priority** (Migrate First):
- Long-lived certificates (10+ years)
- Root CA keys
- Data with long confidentiality requirements
- Government/defense systems

**Medium Priority**:
- Enterprise applications
- Financial systems
- Healthcare data
- E-commerce platforms

**Low Priority** (Migrate Last):
- Short-lived sessions
- Public web traffic
- Non-sensitive data

#### 1.3 Performance Baseline

**Action**: Benchmark current cryptographic performance

**Metrics to Measure**:
- TLS handshake latency
- Signature generation/verification time
- Key generation time
- Throughput (ops/sec)
- Memory usage
- Network bandwidth

**Use This Project**: Run benchmarks to understand PQC performance

### Phase 2: Planning (2-4 months)

#### 2.1 Select Algorithms

**Decision Matrix**:

| Use Case | KEM Algorithm | Signature Algorithm | Rationale |
|----------|---------------|---------------------|-----------|
| IoT/Embedded | ML-KEM-512 | ML-DSA-44 | Resource-constrained |
| Web Servers | ML-KEM-768 | ML-DSA-65 | Balanced performance |
| Enterprise | ML-KEM-768 | ML-DSA-65 | Standard choice |
| Critical Infra | ML-KEM-1024 | ML-DSA-87 | Maximum security |
| Mobile Apps | ML-KEM-768 | ML-DSA-65 | Battery/bandwidth aware |

#### 2.2 Choose Migration Strategy

**Recommended Path**:
1. **Year 1**: Hybrid deployment (PQC + Classical)
2. **Year 2-3**: Increase PQC usage, reduce classical
3. **Year 4+**: PQC-only mode

#### 2.3 Update Architecture

**Design Changes**:
- Increase certificate storage (larger keys)
- Expand network bandwidth (larger handshakes)
- Update HSMs (PQC support)
- Modify APIs (larger payloads)
- Enhance monitoring (new metrics)

### Phase 3: Implementation (3-6 months)

#### 3.1 Library Selection

**Recommended Libraries**:

**C/C++**:
- ✅ **liboqs** (Open Quantum Safe) - Production-ready
- ✅ **PQClean** - Reference implementations

**Python**:
- ✅ **liboqs-python** - Wrapper for liboqs
- ✅ **pqcrypto** - Pure Python (slower)

**Go**:
- ✅ **CIRCL** (Cloudflare) - Production-ready
- ✅ **liboqs-go** - Wrapper for liboqs

**Java**:
- ✅ **Bouncy Castle** - PQC support added
- ✅ **liboqs-java** - Wrapper for liboqs

**Rust**:
- ✅ **pqcrypto** - Safe Rust bindings
- ✅ **oqs-rust** - Wrapper for liboqs

#### 3.2 Integration Points

**TLS/SSL**:
- Update to TLS 1.3
- Use OQS-OpenSSL provider
- Configure hybrid cipher suites

**SSH**:
- Use OQS-OpenSSH fork
- Configure hybrid key exchange

**VPN**:
- Update to WireGuard with PQC
- Or use OQS-OpenVPN

**Code Signing**:
- Update signing tools
- Distribute new root certificates

#### 3.3 Key Management

**New Requirements**:
- Larger key storage (10-40x increase)
- Updated key generation procedures
- New key rotation policies
- HSM firmware updates (if applicable)

### Phase 4: Testing (2-4 months)

#### 4.1 Functional Testing

**Test Cases**:
- [ ] Key generation succeeds
- [ ] Encryption/decryption works
- [ ] Signature generation/verification works
- [ ] Certificate validation works
- [ ] Hybrid mode operates correctly
- [ ] Fallback to classical works (if hybrid)

#### 4.2 Performance Testing

**Benchmarks** (Use This Project):
- Latency under load
- Throughput at scale
- Memory consumption
- CPU utilization
- Network bandwidth

**Acceptance Criteria**:
- Latency increase < 50% (acceptable for most apps)
- Throughput decrease < 30%
- Memory increase < 100%

#### 4.3 Security Testing

**Validation**:
- [ ] Correct algorithm parameters
- [ ] Proper random number generation
- [ ] No timing side-channels
- [ ] Secure key deletion
- [ ] Certificate chain validation

**Tools**:
- OpenSSL s_client/s_server
- Wireshark for protocol analysis
- Valgrind for memory leaks
- Side-channel testing tools

#### 4.4 Interoperability Testing

**Test Scenarios**:
- PQC client ↔ PQC server
- PQC client ↔ Classical server (hybrid)
- Classical client ↔ PQC server (hybrid)
- Cross-vendor compatibility

### Phase 5: Deployment (3-6 months)

#### 5.1 Pilot Deployment

**Start Small**:
- Internal systems first
- Non-critical applications
- Limited user base
- Easy rollback plan

**Monitor**:
- Performance metrics
- Error rates
- User feedback
- Security incidents

#### 5.2 Gradual Rollout

**Phased Approach**:
1. **10%** of traffic (1 month)
2. **25%** of traffic (1 month)
3. **50%** of traffic (1 month)
4. **75%** of traffic (1 month)
5. **100%** of traffic (final)

**Rollback Plan**:
- Keep classical systems running
- Feature flags for quick disable
- Automated monitoring and alerts

#### 5.3 Full Production

**Cutover**:
- Announce migration timeline
- Update documentation
- Train support staff
- Monitor closely for 30 days

### Phase 6: Maintenance (Ongoing)

#### 6.1 Monitoring

**Metrics to Track**:
- PQC usage percentage
- Performance trends
- Error rates
- Security events

#### 6.2 Updates

**Stay Current**:
- Monitor NIST announcements
- Update libraries regularly
- Apply security patches
- Review new research

#### 6.3 Optimization

**Continuous Improvement**:
- Profile performance bottlenecks
- Optimize hot paths
- Consider hardware acceleration
- Evaluate new algorithms

---

## Code Examples

### Example 1: ML-KEM Key Exchange (Python)

**Classical (ECDH)**:
```python
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

# Alice
alice_private = ec.generate_private_key(ec.SECP256R1())
alice_public = alice_private.public_key()

# Bob
bob_private = ec.generate_private_key(ec.SECP256R1())
bob_public = bob_private.public_key()

# Shared secret
alice_shared = alice_private.exchange(ec.ECDH(), bob_public)
bob_shared = bob_private.exchange(ec.ECDH(), alice_public)

# Derive key
kdf = HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=b'')
alice_key = kdf.derive(alice_shared)
bob_key = kdf.derive(bob_shared)
```

**PQC (ML-KEM)**:
```python
import oqs

# Bob generates keypair
with oqs.KeyEncapsulation("Kyber768") as kem:
    bob_public = kem.generate_keypair()
    
    # Alice encapsulates secret
    ciphertext, alice_shared = kem.encap_secret(bob_public)
    
    # Bob decapsulates
    bob_shared = kem.decap_secret(ciphertext)
    
    # alice_shared == bob_shared
    assert alice_shared == bob_shared
```

**Hybrid (ML-KEM + ECDH)**:
```python
import oqs
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

# Classical ECDH
alice_ec_private = ec.generate_private_key(ec.SECP256R1())
alice_ec_public = alice_ec_private.public_key()
bob_ec_private = ec.generate_private_key(ec.SECP256R1())
bob_ec_public = bob_ec_private.public_key()
ec_shared_alice = alice_ec_private.exchange(ec.ECDH(), bob_ec_public)
ec_shared_bob = bob_ec_private.exchange(ec.ECDH(), alice_ec_public)

# PQC ML-KEM
with oqs.KeyEncapsulation("Kyber768") as kem:
    pqc_public = kem.generate_keypair()
    ciphertext, pqc_shared_alice = kem.encap_secret(pqc_public)
    pqc_shared_bob = kem.decap_secret(ciphertext)

# Combine both secrets
hybrid_shared_alice = ec_shared_alice + pqc_shared_alice
hybrid_shared_bob = ec_shared_bob + pqc_shared_bob

# Derive final key
kdf = HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=b'hybrid')
alice_key = kdf.derive(hybrid_shared_alice)
bob_key = kdf.derive(hybrid_shared_bob)
```

### Example 2: ML-DSA Signatures (Python)

**Classical (ECDSA)**:
```python
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes

# Generate keypair
private_key = ec.generate_private_key(ec.SECP256R1())
public_key = private_key.public_key()

# Sign
message = b"Important message"
signature = private_key.sign(message, ec.ECDSA(hashes.SHA256()))

# Verify
try:
    public_key.verify(signature, message, ec.ECDSA(hashes.SHA256()))
    print("Signature valid")
except:
    print("Signature invalid")
```

**PQC (ML-DSA)**:
```python
import oqs

# Generate keypair
with oqs.Signature("Dilithium3") as sig:
    public_key = sig.generate_keypair()
    
    # Sign
    message = b"Important message"
    signature = sig.sign(message)
    
    # Verify
    is_valid = sig.verify(message, signature, public_key)
    print(f"Signature valid: {is_valid}")
```

### Example 3: TLS Configuration

**OpenSSL with OQS Provider**:
```bash
# Generate PQC certificate
openssl req -x509 -new -newkey kyber768 -keyout server.key -out server.crt -nodes -days 365

# Start server with hybrid cipher suite
openssl s_server -cert server.crt -key server.key \
  -groups kyber768:x25519 \
  -sigalgs dilithium3:ecdsa_secp256r1_sha256

# Connect with client
openssl s_client -connect localhost:4433 \
  -groups kyber768:x25519 \
  -sigalgs dilithium3:ecdsa_secp256r1_sha256
```

---

## Testing and Validation

### Test Checklist

#### Functional Tests
- [ ] Key generation produces valid keys
- [ ] Encryption/decryption round-trip works
- [ ] Signature generation/verification works
- [ ] Invalid signatures are rejected
- [ ] Corrupted ciphertexts fail decryption
- [ ] Key serialization/deserialization works

#### Performance Tests
- [ ] Latency meets requirements
- [ ] Throughput meets requirements
- [ ] Memory usage acceptable
- [ ] CPU usage acceptable
- [ ] Scales under load

#### Security Tests
- [ ] Uses cryptographic RNG
- [ ] No timing side-channels
- [ ] No cache side-channels
- [ ] Secure memory handling
- [ ] Proper error handling (no leaks)

#### Interoperability Tests
- [ ] Works with other PQC implementations
- [ ] Hybrid mode compatible with classical
- [ ] Cross-platform compatibility
- [ ] Protocol version negotiation works

---

## Common Pitfalls

### Pitfall 1: Insufficient Testing

**Problem**: Deploying without adequate testing  
**Impact**: Production failures, security vulnerabilities  
**Solution**: Follow comprehensive test plan (Phase 4)

### Pitfall 2: Ignoring Performance

**Problem**: Not benchmarking before deployment  
**Impact**: Unacceptable latency, poor user experience  
**Solution**: Use this project to benchmark, set acceptance criteria

### Pitfall 3: Hardcoded Algorithms

**Problem**: Algorithm names hardcoded in code  
**Impact**: Difficult to update when standards change  
**Solution**: Use configuration files, crypto-agility patterns

### Pitfall 4: Inadequate Key Storage

**Problem**: Not accounting for larger key sizes  
**Impact**: Storage failures, truncated keys  
**Solution**: Increase database column sizes, file buffers

### Pitfall 5: Skipping Hybrid Phase

**Problem**: Direct replacement without hybrid transition  
**Impact**: Compatibility issues, higher risk  
**Solution**: Use hybrid approach (Strategy 1)

### Pitfall 6: Poor Random Number Generation

**Problem**: Using weak RNG for key generation  
**Impact**: Predictable keys, complete security failure  
**Solution**: Use OS-provided cryptographic RNG (/dev/urandom, CryptGenRandom)

### Pitfall 7: Timing Side-Channels

**Problem**: Using non-constant-time implementations  
**Impact**: Secret key leakage through timing attacks  
**Solution**: Use vetted libraries (liboqs, PQClean)

### Pitfall 8: Ignoring Backward Compatibility

**Problem**: Breaking compatibility with legacy systems  
**Impact**: Service disruption, customer complaints  
**Solution**: Maintain classical support during transition

---

## Migration Checklist

### Pre-Migration
- [ ] Inventory all cryptographic usage
- [ ] Prioritize systems for migration
- [ ] Benchmark current performance
- [ ] Select PQC algorithms
- [ ] Choose migration strategy
- [ ] Update architecture designs
- [ ] Select libraries and tools
- [ ] Train development team

### Implementation
- [ ] Integrate PQC libraries
- [ ] Implement hybrid mode
- [ ] Update key management
- [ ] Modify storage systems
- [ ] Update APIs and protocols
- [ ] Implement monitoring
- [ ] Create rollback plan

### Testing
- [ ] Functional testing complete
- [ ] Performance testing complete
- [ ] Security testing complete
- [ ] Interoperability testing complete
- [ ] Load testing complete
- [ ] Penetration testing complete

### Deployment
- [ ] Pilot deployment successful
- [ ] Gradual rollout plan ready
- [ ] Monitoring dashboards configured
- [ ] Support team trained
- [ ] Documentation updated
- [ ] Rollback procedures tested

### Post-Migration
- [ ] Monitor performance metrics
- [ ] Track error rates
- [ ] Collect user feedback
- [ ] Optimize performance
- [ ] Plan for updates
- [ ] Document lessons learned

---

## Resources

### Tools
- **This Project**: Benchmark PQC performance
- **OQS-OpenSSL**: TLS with PQC
- **OQS-OpenSSH**: SSH with PQC
- **Wireshark**: Protocol analysis

### Documentation
- NIST FIPS 203/204 standards
- OQS documentation
- Migration case studies

### Support
- OQS mailing list
- NIST PQC forum
- Stack Overflow (tag: post-quantum-cryptography)

---

## Conclusion

**Migration is inevitable**. The quantum threat is real, and the time to prepare is now.

**Key Takeaways**:
1. Start with assessment and planning
2. Use hybrid approach for safety
3. Test thoroughly before production
4. Deploy gradually with monitoring
5. Maintain crypto-agility for future updates

**Timeline**: Plan for 12-18 months for complete migration

**Success Criteria**: 
- ✅ All critical systems using PQC
- ✅ Performance meets requirements
- ✅ No security incidents
- ✅ Smooth user experience

**The future is quantum-safe. Start your migration today.**
