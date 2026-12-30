# Hub v2.0 - Smart Command Discovery Demo
# VHS tape demonstrating 3-layer navigation in Claude Code

# Output configuration
Output docs/demos/hub-v2.gif
Set FontSize 16
Set Width 1400
Set Height 900
Set Theme "Dracula"
Set Padding 25
Set TypingSpeed 80ms

# Title screen
Type "Hub v2.0 - Smart Command Discovery"
Sleep 1.5s
Enter 2

# Layer 1: Main Menu
Type "User: /craft:hub"
Sleep 800ms
Enter 2
Sleep 500ms

# Show main menu
Type "┌───────────────────────────────────────────────────────┐"
Enter
Type "│ 🛠️  CRAFT - Full Stack Developer Toolkit              │"
Enter
Type "│ 48 Commands | 41 Skills | 2 Agents                   │"
Enter
Type "├───────────────────────────────────────────────────────┤"
Enter
Type "│                                                       │"
Enter
Type "│ 💻 CODE (13)    🧪 TEST (1)     📄 DOCS (2)          │"
Enter
Type "│ 🔀 GIT (1)      🌐 SITE (1)     🏗️  ARCH (4)          │"
Enter
Type "│ 🔄 CI (8)       📦 DIST (2)     📋 PLAN (1)          │"
Enter
Type "│                                                       │"
Enter
Type "│ 💡 Tip: /craft:hub <category> to explore            │"
Enter
Type "└───────────────────────────────────────────────────────┘"
Enter
Sleep 3s
Enter 2

# Layer 2: Category View
Type "User: /craft:hub code"
Sleep 800ms
Enter 2
Sleep 500ms

# Show category view
Type "┌───────────────────────────────────────────────────────┐"
Enter
Type "│ 💻 CODE COMMANDS (13 total)                          │"
Enter
Type "│ Code Quality & Development Tools                     │"
Enter
Type "├───────────────────────────────────────────────────────┤"
Enter
Type "│                                                       │"
Enter
Type "│ ANALYSIS                                              │"
Enter
Type "│   /craft:code:lint [mode]      Quality checks        │"
Enter
Type "│   /craft:code:docs-check       Docs pre-flight       │"
Enter
Type "│   /craft:code:deps-audit       Security scan         │"
Enter
Type "│                                                       │"
Enter
Type "│ DEVELOPMENT                                           │"
Enter
Type "│   /craft:code:test-gen         Generate tests        │"
Enter
Type "│                                                       │"
Enter
Type "│ 🔙 Back: /craft:hub                                  │"
Enter
Type "│ 📚 Detail: /craft:hub code:lint                      │"
Enter
Type "└───────────────────────────────────────────────────────┘"
Enter
Sleep 3s
Enter 2

# Layer 3: Command Detail
Type "User: /craft:hub code:lint"
Sleep 800ms
Enter 2
Sleep 500ms

# Show command detail
Type "┌───────────────────────────────────────────────────────┐"
Enter
Type "│ 📚 COMMAND: /craft:code:lint                         │"
Enter
Type "├───────────────────────────────────────────────────────┤"
Enter
Type "│                                                       │"
Enter
Type "│ MODES                                                 │"
Enter
Type "│   default  (<10s)    Quick checks                    │"
Enter
Type "│   debug    (<120s)   Verbose output                  │"
Enter
Type "│   optimize (<180s)   Performance focus               │"
Enter
Type "│   release  (<300s)   Full audit                      │"
Enter
Type "│                                                       │"
Enter
Type "│ USAGE                                                 │"
Enter
Type "│   /craft:code:lint                                    │"
Enter
Type "│   /craft:code:lint debug                              │"
Enter
Type "│   /craft:code:lint release                            │"
Enter
Type "│                                                       │"
Enter
Type "│ 🔙 Back to CODE: /craft:hub code                     │"
Enter
Type "│ 🏠 Back to Hub: /craft:hub                           │"
Enter
Type "└───────────────────────────────────────────────────────┘"
Enter
Sleep 3s
Enter 2

# Key features
Type "✨ Key Features:"
Enter
Type "• Zero maintenance - auto-detects 48 commands"
Enter
Type "• ADHD-friendly - progressive disclosure"
Enter
Type "• Fast - <2ms cached, 12ms uncached"
Enter
Type "• Always accurate - no hardcoded lists"
Sleep 2s
