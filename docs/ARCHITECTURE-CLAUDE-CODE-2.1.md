# Claude Code 2.1.0 Integration - Architecture

**Version**: 1.0.0
**Last Updated**: 2026-01-17

## System Overview

The Claude Code 2.1.0 integration enhances the Craft plugin with intelligent task routing, hot-reload validation, and agent orchestration capabilities across 4 implementation waves.

```mermaid
flowchart TB
    subgraph "User Interface"
        User[User Task]
    end

    subgraph "Wave 1: Foundation"
        Do["/craft:do Command"]
        Scorer[Complexity Scorer]
        Check["/craft:check Command"]
        Validators[Hot-Reload Validators]
        Hooks[Orchestration Hooks]
    end

    subgraph "Wave 2: Intelligence"
        Router{Routing Decision}
        Commands[Craft Commands]
        Sequence[Command Sequence]
        Orchestrator[Orchestrator-v2]
        Discovery[Validator Discovery]
    end

    subgraph "Wave 3: Scale"
        Resilience[Agent Resilience]
        Ecosystem[Validator Ecosystem]
        Resume[Native Agent Resume]
    end

    subgraph "Infrastructure"
        Cache[".craft/cache/"]
        Logs[".craft/logs/"]
        State["Session State (JSON)"]
    end

    User --> Do
    User --> Check

    Do --> Scorer
    Scorer --> Router

    Router -->|Score 0-3| Commands
    Router -->|Score 4-7| Sequence
    Router -->|Score 8-10| Orchestrator

    Check --> Discovery
    Discovery --> Validators

    Orchestrator --> Hooks
    Hooks --> Cache
    Hooks --> Logs
    Hooks --> State

    Orchestrator --> Resilience
    Validators --> Ecosystem
    Orchestrator --> Resume

    style Wave1 fill:#e1f5ff
    style Wave2 fill:#fff4e1
    style Wave3 fill:#e8f5e9
```

---

## Component Architecture

### Wave 1: Foundation Layer

#### 1. Complexity Scoring Engine

**Purpose**: Analyze task complexity and recommend routing strategy

```mermaid
flowchart LR
    Task[Task Description] --> Parse[Text Parser]
    Parse --> F1[Multi-step?]
    Parse --> F2[Cross-category?]
    Parse --> F3[Planning needed?]
    Parse --> F4[Research needed?]
    Parse --> F5[Multi-file?]

    F1 -->|+2| Score
    F2 -->|+2| Score
    F3 -->|+2| Score
    F4 -->|+2| Score
    F5 -->|+2| Score

    Score[Calculate Score] --> Cap{Score > 10?}
    Cap -->|Yes| Max[Cap at 10]
    Cap -->|No| Final[Final Score]
    Max --> Final

    Final --> Route{Routing}
    Route -->|0-3| Cmd[Commands]
    Route -->|4-7| Agt[Command Sequence]
    Route -->|8-10| Orch[Orchestrator]

    style Score fill:#bbdefb
    style Route fill:#fff9c4
```

**Implementation**: `utils/complexity_scorer.py`

**Key Functions**:

- `calculate_complexity_score(task)` - Returns 0-10 score
- `get_routing_decision(score)` - Maps score to strategy
- `explain_score(task)` - Detailed breakdown

---

#### 2. Hot-Reload Validation System

**Purpose**: Auto-discover and execute validators without restart

```mermaid
flowchart TB
    subgraph "Discovery Phase"
        Scan[Scan .claude-plugin/skills/validation/]
        Parse[Parse YAML Frontmatter]
        Filter{hot_reload: true?}
    end

    subgraph "Execution Phase"
        Fork[Fork Context]
        Run[Run Validator]
        Collect[Collect Results]
    end

    subgraph "Validators"
        V1[test-coverage.md]
        V2[broken-links.md]
        V3[lint-check.md]
        V4[ci-bash-suites.md]
        V5[guard-consistency.md]
        V6[skill-standards-check.md]
        V7[version-check.md]
    end

    Scan --> Parse
    Parse --> Filter
    Filter -->|Yes| V1
    Filter -->|Yes| V2
    Filter -->|Yes| V3 & V4 & V5 & V6 & V7

    V1 & V2 & V3 & V4 & V5 & V6 & V7 --> Fork
    Fork --> Run
    Run --> Collect

    style Filter fill:#c8e6c9
    style Fork fill:#ffe0b2
```

**Features**:

- **Auto-discovery**: Scans `validation/` directory
- **YAML parsing**: Extracts `hot_reload` flag
- **Forked execution**: Isolated context per validator
- **Mode-aware**: Different thresholds per execution mode

---

#### 3. Orchestration Hooks

**Purpose**: Lifecycle management for agent orchestration

!!! note "Not registered by default"
    `orchestrate-hooks.sh` ships with craft, but `plugin.json` does not register it. Wire it into your
    own settings to use it (see `.claude-plugin/hooks/README.md`). The flow below applies only after
    that.

```mermaid
sequenceDiagram
    participant User
    participant Orchestrator
    participant Hook
    participant Cache
    participant Logs

    User->>Orchestrator: Invoke /craft:orch
    Orchestrator->>Hook: PreToolUse event
    Hook->>Hook: Check resource limits
    Hook->>Cache: Check active agents
    alt Under limit
        Hook-->>Orchestrator: Proceed
        Orchestrator->>Hook: PostToolUse event
        Hook->>Cache: Update status
        Hook->>Logs: Log completion
    else Over limit
        Hook-->>Orchestrator: Queue (resource limit)
    end
    Orchestrator->>Hook: Stop event
    Hook->>Cache: Save session state
    Hook->>Logs: Archive old logs
```

**Events**:

- **PreToolUse**: Resource limit checking
- **PostToolUse**: Status tracking, duration logging
- **Stop**: Session state persistence, log archival

**Mode-Aware Limits**:

```bash
debug:    MAX_AGENTS=1
default:  MAX_AGENTS=2
optimize: MAX_AGENTS=4
release:  MAX_AGENTS=4
```

---

### Wave 2: Intelligence Layer

#### 4. Smart Routing System

**Purpose**: Route tasks to optimal execution strategy

```mermaid
flowchart TB
    Task[User Task] --> Score[Complexity Scorer]

    Score --> R0_3{Score 0-3}
    Score --> R4_7{Score 4-7}
    Score --> R8_10{Score 8-10}

    R0_3 -->|Simple| Map1[Map to Command]
    Map1 --> Exec1["/craft:code:lint"]
    Map1 --> Exec2["/craft:test"]
    Map1 --> Exec3["dev/git skill: git status"]

    R4_7 -->|Medium| Map2[Craft command sequence]
    Map2 --> A1["/craft:code:lint"]
    A1 --> A2["/craft:test"]

    R8_10 -->|Complex| Map3[Orchestrator]
    Map3 --> O1[orchestrator-v2]
    O1 --> Multi[Multi-agent coordination]

    style R0_3 fill:#c8e6c9
    style R4_7 fill:#fff9c4
    style R8_10 fill:#ffccbc
```

**Routing Table**:

| Score Range | Strategy | Example |
|-------------|----------|---------|
| 0-3 | Direct command | "lint code" → `/craft:code:lint` |
| 4-7 | Command sequence | "lint code and run tests" → `/craft:code:lint`, then `/craft:test` |
| 8-10 | Orchestrator | "design auth with OAuth2, tests, docs" → orchestrator-v2 |

---

#### 5. Validator Discovery Engine

**Purpose**: Dynamic validator loading without restart

```mermaid
flowchart LR
    subgraph "Scan Phase"
        S1[List files in validation/]
        S2[Read frontmatter]
        S3[Parse YAML]
    end

    subgraph "Filter Phase"
        F1{hot_reload?}
        F2{context: fork?}
        F3{category: validation?}
    end

    subgraph "Register Phase"
        R1[Add to validator list]
        R2[Configure execution]
    end

    S1 --> S2 --> S3
    S3 --> F1
    F1 -->|true| F2
    F2 -->|true| F3
    F3 -->|true| R1
    R1 --> R2

    style F1 fill:#c8e6c9
    style R1 fill:#bbdefb
```

**Discovery Criteria**:

1. Location: `.claude-plugin/skills/validation/*.md`
2. Frontmatter: `hot_reload: true`
3. Context: `context: fork`
4. Category: `category: validation`

---

### Wave 3: Scale Layer

#### 6. Agent Resilience Patterns

**Purpose**: Ensure reliable agent execution with auto-recovery

```mermaid
stateDiagram-v2
    [*] --> CLOSED: Initial State

    CLOSED --> Executing: Agent Start
    Executing --> SUCCESS: Completed
    Executing --> ERROR: Failure

    ERROR --> Retry: Recoverable Error
    Retry --> HALF_OPEN: Max Retries
    Retry --> Executing: Backoff & Retry

    HALF_OPEN --> TestCall: Test Execution
    TestCall --> CLOSED: Success
    TestCall --> OPEN: Failure

    OPEN --> [*]: Circuit Open (Stop)

    SUCCESS --> [*]: Agent Complete

    note right of Retry
        Exponential Backoff
        2s → 4s → 8s → 16s
    end note

    note right of OPEN
        Circuit Breaker
        Prevents cascading failures
    end note
```

**Recovery Strategies**:

1. **Retry with Backoff**: Exponential delay (2s, 4s, 8s, 16s)
2. **Circuit Breaker**: CLOSED → HALF_OPEN → OPEN states
3. **Graceful Degradation**: Fall back to simpler strategy
4. **Timeout Protection**: Max execution time per mode
5. **Error Categorization**: 5 types (transient, permanent, etc.)

---

#### 7. Validator Ecosystem

**Purpose**: Community-contributed validators marketplace

```mermaid
flowchart TB
    subgraph "Developer"
        D1[Write Validator]
        D2[Test Locally]
        D3[Publish to GitHub]
    end

    subgraph "Marketplace"
        M1[GitHub Repository]
        M2[Validator Registry]
        M3[Version Control]
    end

    subgraph "User"
        U1[Browse Marketplace]
        U2[Install Validator]
        U3[Auto-discovered]
    end

    subgraph "Craft Plugin"
        C1[Discovery Scan]
        C2[Hot-reload]
        C3[Execute]
    end

    D1 --> D2 --> D3
    D3 --> M1
    M1 --> M2
    M2 --> M3

    U1 --> M2
    U2 --> M1
    U3 --> C1

    C1 --> C2
    C2 --> C3

    style M2 fill:#e1bee7
    style C2 fill:#c8e6c9
```

**Features**:

- `gen-validator` template generator (a `preflight-check` skill reference; ask Claude to "generate a validator")
- Best practices in the same reference
- Sharing through the `craft-plugin-validator` GitHub topic
- Semantic versioning
- Hot-reload support

---

## Data Flow Architecture

### Task Routing Flow

```mermaid
flowchart TD
    Start([User Task]) --> Parse[Parse Task]
    Parse --> Score[Calculate Complexity]

    Score --> D1{Score?}

    D1 -->|0-3| Strategy1[Command Strategy]
    D1 -->|4-7| Strategy2[Command Sequence Strategy]
    D1 -->|8-10| Strategy3[Orchestrator Strategy]

    Strategy1 --> Map1[Map to Command]
    Map1 --> Exec1[Execute Command]

    Strategy2 --> Select[Choose Commands]
    Select --> Exec2[Run Commands in Order]

    Strategy3 --> Multi[Multi-agent Plan]
    Multi --> Fork2[Fork Contexts]
    Fork2 --> Coord[Coordinate Agents]
    Coord --> Hook[Orchestration Hooks]

    Exec1 --> Result
    Exec2 --> Result
    Hook --> Result

    Result([Return Result])

    style D1 fill:#fff9c4
    style Strategy1 fill:#c8e6c9
    style Strategy2 fill:#bbdefb
    style Strategy3 fill:#ffccbc
```

---

### Validator Execution Flow

```mermaid
flowchart LR
    subgraph "Discovery"
        A1[Scan validation/]
        A2[Parse Frontmatter]
        A3[Filter hot_reload]
    end

    subgraph "Preparation"
        B1[Check Mode]
        B2[Set Thresholds]
        B3[Fork Context]
    end

    subgraph "Execution"
        C1[Run Validator 1]
        C2[Run Validator 2]
        C3[Run Validator 3]
    end

    subgraph "Aggregation"
        D1[Collect Results]
        D2[Format Output]
        D3[Return Summary]
    end

    A1 --> A2 --> A3
    A3 --> B1 --> B2 --> B3
    B3 --> C1 & C2 & C3
    C1 & C2 & C3 --> D1
    D1 --> D2 --> D3

    style B2 fill:#fff9c4
    style B3 fill:#e1bee7
```

---

## Deployment Architecture

### File Structure

```
craft/
├── .claude-plugin/
│   ├── hooks/
│   │   └── orchestrate-hooks.sh       # Orchestration lifecycle
│   └── skills/
│       └── validation/
│           ├── broken-links.md        # Hot-reload validators
│           ├── ci-bash-suites.md
│           ├── guard-consistency.md
│           ├── lint-check.md
│           ├── skill-standards-check.md
│           ├── test-coverage.md
│           └── version-check.md
├── commands/
│   ├── do.md                          # Smart routing
│   ├── check.md                       # Validator discovery
│   └── orch.md                        # Multi-agent coordination
├── utils/
│   └── complexity_scorer.py           # Scoring algorithm
├── tests/
│   ├── test_complexity_scoring.py     # 15 tests
│   ├── test_hot_reload_validators.py  # 9 tests
│   └── test_agent_hooks.py            # 13 tests
└── docs/
    ├── TESTING-CLAUDE-CODE-2.1.md     # Test guide
    ├── API-REFERENCE-CLAUDE-CODE-2.1.md   # API docs
    └── ARCHITECTURE-CLAUDE-CODE-2.1.md    # This file
```

---

### Runtime Directories

The orchestration hook creates these when you register it.

```
.craft/
├── cache/
│   ├── agent-*.status                 # Agent status tracking
│   ├── agent-results.cache            # Agent results
│   └── last-orchestration.json        # Session summary
└── logs/
    └── orchestration.log              # Timestamped logs
```

---

## Integration Points

### 1. Command Layer Integration

**Entry Points**:

- `/craft:do <task>` - Invokes complexity scorer
- `/craft:check` - Invokes validator discovery

**Dependencies**:

- `utils/complexity_scorer.py`
- `.claude-plugin/skills/validation/*.md`

---

### 2. Agent Layer Integration

**Agents Enhanced**:

- `orchestrator-v2` - Version 2.1.0 → 2.3.0
  - Forked context execution
  - Resilience patterns
  - Native agent resume (`agentId`)

**Hook Integration** (only when you register the hook):

- PreToolUse: Resource limit checking
- PostToolUse: Status updates, logging
- Stop: Session state persistence

---

### 3. Infrastructure Integration

**Directories Created by the Hook**:

- `.craft/cache/` - Agent status, session state
- `.craft/logs/` - Timestamped orchestration logs

**State Management**:

- Session state: JSON file (`last-orchestration.json`)
- Agent status: File-based tracking
- Log archival: Keep last 10 sessions

---

## Performance Considerations

### Execution Times

| Operation | Time | Notes |
|-----------|------|-------|
| Complexity scoring | < 1ms | In-memory calculation |
| Validator discovery | < 10ms | Filesystem scan + YAML parse |
| Agent hook execution | < 5ms | Shell script overhead |
| Session state save | < 2ms | JSON serialization |

### Resource Limits

| Mode | Max Agents | Coverage | Timeout |
|------|------------|----------|---------|
| debug | 1 | 60% | 120s |
| default | 2 | 70% | 10s |
| optimize | 4 | 75% | 180s |
| release | 4 | 90% | 300s |

---

## Security Considerations

### 1. Validator Execution

- **Forked context**: Isolated execution environment

### 2. Session State

- **Local only**: The hook writes to `.craft/` and makes no network calls

### 3. Hook Execution

- **Syntax validation**: The test suite runs `bash -n` on the script
- **Error handling**: `set -eo pipefail` for fail-fast
- **Resource limits**: Mode-aware agent caps

---

## Scalability

### Horizontal Scaling

**Multi-agent Coordination**:

- Parallel execution (mode-dependent limits)
- Independent forked contexts
- No shared state between agents

**Validator Ecosystem**:

- Unlimited validators (discovery-based)
- Community contributions
- No central registry dependency

### Vertical Scaling

**Performance Optimization**:

- Complexity scoring: O(n) where n = task length
- Validator discovery: O(m) where m = validator count
- Hook execution: O(1) constant time

---

## Future Enhancements

### Planned Features

1. **E2E Tests** (12 planned)
   - Command routing integration
   - Validator discovery flows
   - Orchestrator resilience patterns

2. **Dogfooding Tests** (3 planned)
   - Real-world feature workflows
   - Pre-commit validation
   - Multi-step orchestration

3. **Performance Monitoring**
   - Execution time tracking
   - Resource usage metrics
   - Agent performance analytics

---

## Related Documentation

- [API Reference](./API-REFERENCE-CLAUDE-CODE-2.1.md) - Complete API documentation
- [Testing Guide](./TESTING-CLAUDE-CODE-2.1.md) - Test suite documentation
- [.STATUS](https://github.com/Data-Wise/craft/blob/main/.STATUS) - Implementation status
- [CLAUDE.md](https://github.com/Data-Wise/craft/blob/main/CLAUDE.md) - Project overview

---

**Last Updated**: 2026-01-17
**Integration Version**: Claude Code 2.1.0
**Architecture Version**: 1.0.0
