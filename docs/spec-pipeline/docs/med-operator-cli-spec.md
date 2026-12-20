# M.E.D OPERATOR CLI
# Sovereign Core Specification
# BUILT BY M.E.D Studios

---

## 1. Core Data Structures

```rust
// Operational Thread Ledger (Append-only, cryptographically verified)
pub struct OperationalThread {
    pub id: Uuid,
    pub mission_name: String,
    pub ledger: Vec<LedgerEntry>,
}

// Ledger entry with cryptographic linking
pub struct LedgerEntry {
    pub id: Uuid,
    pub entry_type: LedgerEntryType,
    pub actor: ActorIdentity,
    pub content: LedgerEntryContent,
    pub prev_hash: Option<[u8; 32]>,
    pub entry_hash: [u8; 32],
}

// System-Level ChangeSet
pub struct ChangeSet {
    pub id: Uuid,
    pub target: ChangeSetTarget,
    pub change_type: ChangeType,
    pub diff: ChangeDiff,
    pub approval_required: bool,
}

// Action Primitive (Traceable operational maneuver)
pub struct ActionContract {
    pub id: Uuid,
    pub plan: String,
    pub command_spec: CommandSpec,
    pub safety_tier_required: SafetyTier,
    pub rollback_path: Option<RollbackPlan>,
}

// Sovereign Safety Tiers (Machine-enforceable)
pub enum SafetyTier {
    Tier0Advisory   = 0, // Read-only, proposals only
    Tier1Controlled = 1, // Sandboxed + explicit approval
    Tier2Sovereign  = 2, // Pre-approved playbooks + policy engine
}
```

---

## 2. Type-Level Safety Guarantees

```rust
pub struct AuthorizedAction<T: Tool> {
    contract: ActionContract<T>,
    _auth: AuthorizationToken,
}

impl<T: Tool> AuthorizedAction<T> {
    pub fn new(contract: ActionContract<T>, auth: AuthorizationToken)
        -> Result<Self, ConstructionError>
    {
        if auth.can_authorize(&contract) {
            Ok(Self { contract, _auth: auth })
        } else {
            Err(ConstructionError::Unauthorized)
        }
    }
    pub fn execute<E: Executor>(self, executor: &E) -> ExecutionResult {
        executor.execute_authorized(self.contract)
    }
}
```

---

## 3. Policy Engine

```rust
impl PolicyEngine {
    pub fn evaluate_with_proof(&self, context: &EvaluationContext)
        -> PolicyEvaluationProof
    {
        let applicable: Vec<&PolicyRule> = self.rules.iter()
            .filter(|r| r.is_applicable(context))
            .collect();

        let governing = applicable.iter()
            .max_by_key(|r| (r.specificity_score,
                             std::cmp::Reverse(r.priority)))
            .unwrap();

        PolicyEvaluationProof {
            context_hash: context.hash(),
            applicable_rules: applicable.iter().map(|r| r.id).collect(),
            governing_rule_id: governing.id,
            decision: governing.effect.decision.clone(),
            evaluation_time_ns: Instant::now().elapsed().as_nanos(),
            policy_version_commitment: self.version_hash(),
        }
    }
}
```

---

## 4. Safety Tier Enforcement

```rust
impl SafetyEnforcer {
    pub fn authorize_action<T: Tool>(
        &self,
        actor: &ActorIdentity,
        action: &ActionContract<T>,
        tool: &T,
    ) -> Result<Authorization, SafetyViolation> {
        if !self.tier_manager.read()
               .can_request_tier(actor, action.safety_tier_required) {
            return Err(SafetyViolation::InsufficientTierAuthority);
        }
        if let Some(thread_id) = &self.current_thread {
            let thread_tier = self.tier_manager.read()
                                  .get_thread_tier(thread_id);
            if action.safety_tier_required > thread_tier {
                return Err(SafetyViolation::TierEscalationWithoutApproval);
            }
        }
        if !tool.is_authorized_for_tier(action.safety_tier_required) {
            return Err(SafetyViolation::ToolNotAuthorized);
        }
        Ok(Authorization::AutoGranted {
            tier: action.safety_tier_required,
            valid_until: Utc::now()
                + action.safety_tier_required.max_approval_latency(),
        })
    }
}
```

---

## 5. CLI Contracts

| Command | Precondition | Postcondition | Invariant |
|---------|-------------|---------------|-----------|
| `thread resume` | Valid thread ID | Ledger verified | No state change without entry |
| `changeset approve` | Caller authorized | Ledger entry added | Requires policy + human approval |
| `action run` | Auth token valid | Result logged + hash-chained | Unauthorized = compile-time impossible |
| `safety tier request` | Actor in policy | Audit trail created | Immutable escalation record |
| `policy evaluate` | Actor + action specified | Allow/deny + proof | Deterministic, version-committed |

---

## 6. Persona-to-Persona Contracts

```rust
// Planner → Specialist (Signed, verifiable)
pub struct PlannerContract {
    pub goal_hash: [u8; 32],
    pub decomposition: Vec<DecomposedStep>,
    pub resource_bounds: ResourceBounds,
    pub risk_assessment: RiskAssessment,
    pub planner_signature: Signature,
}

// Specialist → Executor (Certificate-gated)
pub struct ExecutionContract<T: Tool> {
    pub tool: T,
    pub preparation: PreparationCertificate,
    pub action_contract: ActionContract<T>,
    pub safety_clearance: SafetyClearance,
}
```

---

## 7. Sovereign Guarantees

| Guarantee | Mechanism |
|-----------|----------|
| Tamper-proof audit trail | SHA-256 hash-chained ledger |
| No unauthorized state changes | `AuthorizedAction` type + compile-time Tier0 |
| Deterministic policy evaluation | O(log n) rule lookup with proof |
| Safety tier non-escalation | Actor/thread/tool validation |
| Verifiable persona contracts | Machine-checkable signatures |
| CLI operational invariants | Explicit pre/postconditions |
| Regulator-ready proofs | Cryptographic version commitments |
