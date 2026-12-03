/* ============================================================
   Resume data - the single source of truth for page content.
   Only facts that exist on the résumé: do not invent metrics,
   employers, links, or outcomes here.
   ============================================================ */
export const DATA = {
  hero: {
    name: 'Sho Byde',
    tag: 'SHO BYDE // SOFTWARE ENGINEER - PNW',
    headline: 'I build software that solves <span class="accent">real problems</span>.',
    headlineText: 'I build software that solves real problems.',
    role: `Engineering manager and individual contributor with <strong>12+ years</strong> building APIs, cloud systems, and client-facing applications. I now teach machines and mentor humans.`,
  },
  about: {
    p1: `I've spent <strong>over 12 years</strong> in software and web development, working primarily in Agile environments across Node.js, Express, Next.js, Vite, and Yii, with deep fluency in JavaScript, PHP, Python, Terraform, C#, and MySQL.`,
    p2: `My track record includes <strong>leading projects</strong>, shipping client-facing applications, implementing OAuth/RBAC authentication at scale, and building large-scale APIs. I care just as much about the people: fostering positive workplace culture, mentoring, and contributing to team life.`,
    p3: `Outside of work I taught an intro computer science class at a local high school, before my regular workday, every day, for a full school year.`,
  },
  stats: [
    { num: 12, suffix: '+', label: 'Years in development' },
    { num: 5, suffix: '+', label: 'Languages shipped in production' },
    { num: 1, suffix: '', label: 'Year of volunteer teaching' },
    { num: 32, suffix: '', label: 'Capabilities on this page' },
  ],
  projects: [
    {
      meta: ['PERSONAL PRODUCT', 'MACOS + LINUX · ALPHA'],
      title: 'Hobnob: private meeting notes, no cloud',
      summary: `Meeting note-takers ship your conversations to someone else's server. I built <strong>Hobnob</strong> to prove you don't need that: a desktop app that records, transcribes, and summarizes meetings <strong>entirely on-device</strong>, with no accounts, no cloud, and no telemetry.`,
      contribution: 'Product and engineering: on-device ML pipeline, app architecture, packaging across macOS and Linux, and the hobnob.info site.',
      stack: ['Whisper (large-v3-turbo)', 'Local GGUF LLMs', 'Live captions', 'macOS (Apple Silicon)', 'Linux (AppImage / .deb / .pacman)'],
      links: [
        { label: 'Visit hobnob.info', url: 'https://hobnob.info/' },
        { label: 'Source & releases', url: 'https://github.com/emberscribe/hobnob' },
      ],
      details: {
        architecture: 'Microphone and system audio are captured locally and streamed through a Whisper pass for real-time captions with speaker labels; after the meeting a high-accuracy large-v3-turbo pass produces the final transcript, which a bundled, user-swappable GGUF LLM turns into structured notes (decisions, action items, open questions) and answers chat questions from the transcript. Nothing leaves the machine at any step.',
        decisions: [
          'Privacy-first by construction: speaker labels are derived from mic-vs-system audio levels instead of any cloud diarization, and calendar integration (macOS + Google) only pulls titles locally.',
          'BYOM (bring your own model): users swap Whisper models and pick their own GGUF LLM, trading accuracy against the ~8 GB RAM/disk budget on the spot.',
          'Shipped a 1.0 on macOS arm64 and Linux in the same week, then iterated 11 alpha releases (v1.0.1 → v1.6.1) from June to September 2026.',
        ],
      },
    },
    {
      meta: ['PERSONAL PROJECT', 'OPEN SOURCE · MIT'],
      title: 'Readback: self-hosted reading for families',
      summary: `Reading-comprehension programs are closed systems: the school picks the quizzes, parents never see them, and the reading log lives on someone else's server. I built <strong>Readback</strong> as the opposite. A parent imports a book list or pulls a title from the Accelerated Reader catalog, a model drafts five questions from the book's metadata, every question gets human review before a reader sees it, and points stay in a local SQLite file. Version 0.2.0 adds the loop that keeps a kid reading: stars, point goals, badges, book stickers, and a five-week report.`,
      contribution: 'Sole engineer: specification, data model, Flask app and server-rendered UI, quiz generation and validation pipeline, optional Accelerated Reader catalog client, rewards and reporting layer, in-place schema migration, Docker packaging, tests, and the design review pass.',
      stack: ['Python 3.10+', 'Flask 3', 'Jinja (no JS)', 'SQLite', 'OpenAI-compatible LLMs', 'httpx', 'Docker', 'pytest'],
      links: [
        { label: 'Source on GitHub', url: 'https://github.com/shobyde/readback' },
        { label: 'Release notes for 0.2.0', url: 'https://github.com/shobyde/readback/releases/tag/v0.2.0' },
      ],
      details: {
        architecture: 'A Flask app with Jinja templates and no JavaScript at all. Books arrive by CSV, matched on ISBN first and then on title plus author, or from an optional Accelerated Reader BookFind lookup that copies the quiz number, ATOS level, interest level and point value while never touching AR quiz content. Generating a quiz is one POST to an OpenAI-compatible /chat/completions endpoint asking for strict JSON; the response is structurally validated before it reaches the parent queue, and approval is what publishes a quiz to readers. Scoring writes to a points ledger that awards a book once per reader, and a reading event can exist without a quiz, so books with no AR test still count. Stars, goals, badges and weekly reports read from that same ledger and are computed on render, never stored. Everything lives in a single SQLite file through stdlib sqlite3, with no ORM.',
        decisions: [
          'Human review is a hard gate, not a hint: approval is refused when any question is structurally invalid, the reasons are shown on the page, and readers only ever see approved quizzes.',
          'Runtime dependencies stay at Flask plus httpx, with sqlite3 from the standard library. No ORM and no migrations framework, so the whole install is a pip install and one database file.',
          'Model-agnostic by configuration: Ollama, LM Studio, or any hosted endpoint that speaks /chat/completions, with one retry when a server rejects the response_format field.',
          'The AR lookup stores catalog metadata only, and it fails loudly when BookFind changes its markup. An empty result list would look like "no such book" and send a parent retrying a title that exists.',
          'Badges are derived from history on every render instead of stored as rows, so correcting a rule cannot leave a reader holding a badge they did not earn and there is no backfill to write.',
          'A finished book with no quiz is a first-class reading event: attempts carry a nullable quiz_id, which keeps the ledger, CSV export and reports on one model instead of a parallel manual log.',
          'Privacy as a design constraint: only book metadata and parent notes leave the process, never book text, reader names, or attempt history. The default bind is 127.0.0.1 and the README states the LAN exposure plainly instead of pretending it is safe.',
          'Two surfaces for two audiences: a playful shelf for young readers and a calmer review queue for parents, both server-rendered so they work on a phone with no JavaScript.',
        ],
      },
    },
    {
      meta: ['PERSONAL PROJECT', 'OPEN SOURCE · MIT'],
      title: 'Groundglass: conformance tests for agent-generated UI',
      summary: `Agents now assemble interfaces at runtime. When a piece goes missing, the renderer skips it and the screen closes up around the gap, so nothing fails and nothing is logged. I built <strong>Groundglass</strong> to make that visible: it rebuilds the surface a stream describes, reports what a renderer would silently drop, then injects twelve faults to prove each class is caught.`,
      contribution: 'Sole engineer: protocol research against the A2UI v1.0 specification, the checker and its diagnostic code contract, fault injectors, the HTML replay renderer, tests, and the reproducible media pipeline.',
      stack: ['Python 3.10+', 'Standard library only', 'A2UI v1.0', 'pytest', 'GitHub Actions'],
      links: [
        { label: 'Source on GitHub', url: 'https://github.com/shobyde/groundglass' },
        { label: 'Why this matters beyond the code', url: '/posts/2026-11-14-what-your-agent-showed-the-customer/' },
      ],
      details: {
        architecture: 'A stream parser, a surface model that applies createSurface and updateComponents into an adjacency list, and a set of checks that run over the assembled result: UAX #31 component ids, dangling child references, cycles, components nothing reaches, @path bindings resolved against the data model, and accessibility rules over the resolved tree. Every finding carries a stable code so the output can gate CI. Replay renders the checked surface to a standalone page where missing pieces become loud placeholders instead of vanishing.',
        decisions: [
          'Check relationships, not shapes: a JSON schema already validates each message. The bugs live between three things that arrive separately, component ids, child references, and the data model, so that is where the checks sit.',
          'The harness tests itself. Each fault injector declares the diagnostic codes it should provoke, and the faults command exits non-zero when one is not detected, which stops the checker from quietly losing coverage as it grows.',
          'Zero runtime dependencies. The whole install is a pip install and a console script, so it drops into a CI job or a pre-commit hook without a toolchain.',
          'Replay exists to make failure legible: unresolved bindings and missing children render as visible placeholders, because a production renderer hiding them is exactly the problem being measured.',
        ],
      },
    },
    {
      meta: ['PERSONAL PROJECT', 'OPEN SOURCE · MIT'],
      title: 'Boaz: an in-browser assistant with no model',
      summary: `Most "AI in your app" features ship weights: a download, a GPU requirement, and answers nobody can check. I built <strong>Boaz</strong> to take the other position. The app declares its capabilities and its facts at build time, the library retrieves and joins them, and every sentence it composes can be traced back to the rows that produced it. It runs this site's own assistant. No model, no API key, nothing leaving the page.`,
      contribution: 'Sole engineer: the capability contract and the build-time manifest extractor, the BM25 retrieval and Datalog rules engines, the tool loop with schema validation and confirmation gates, the audit and bench harnesses, the Vite and React bindings, the documentation, and the site integration it runs on.',
      stack: ['TypeScript', 'Vite', 'Datalog (rules)', 'BM25 retrieval', 'A2UI surfaces'],
      links: [
        { label: 'Read the product page', url: '/boaz/' },
        { label: 'Source & releases', url: 'https://github.com/shobyde/boaz' },
      ],
      details: {
        architecture: 'A Vite plugin scans defineCapability() and defineKnowledge() declarations with the TypeScript AST and emits one JSON manifest, which the runtime treats as the closed list of what exists. A question is ranked against that manifest with BM25, then either answered by a declared rule (a small Datalog subset: joins, scoped assumptions, a depth cap, and asked() terms injected from the question) or handed to a keyword engine that navigates and calls actions. Rules can declare tool steps, so a question about live data runs the app\'s own capability and turns the structured result into facts for that turn. Replies stream as deltas on the same event channel as tool steps, and an answer carries the goal, the terms it matched and the rule it applied. The app never hands the library a DOM dump, and the library never generates code: it matches a parsed id against the manifest and calls the handler registered for it.',
        decisions: [
          'No bundled model. Earlier versions shipped WebLLM and Chrome\'s Prompt API; both are gone. A multi-hundred-megabyte download and a GPU requirement are three good reasons for a visitor not to get an answer, and none of them buy a reply that can be checked.',
          'The build is the source of truth. Capabilities live beside the feature that owns them and are extracted statically, so the manifest cannot drift from the app, and a feature without a declaration is invisible to the assistant by construction.',
          'Safety is structural, not prompted: ids must exist in the manifest, arguments are validated against the JSON Schema with one corrective retry, mutating actions pass a confirmation gate, and a turn is capped at three sequential calls.',
          'The harnesses ship with the package. audit asks every probe and reports the engine\'s own decision (the rule that planned a call, the capability that ran, the paragraph quoted) and exits 1 on a miss; bench scores the composed copy for fidelity, paraphrase spread, opener variety and stability.',
          'When the facts run out it reads the page it already has, and names what it found. It answers "which projects use TypeScript" with the project that does, and "no project stack lists Cobol" rather than inventing a sentence.',
        ],
      },
    },
    {
      meta: ['PERSONAL PROJECT', 'LIVE'],
      title: 'shobyde.com: resume + daily engineering log',
      summary: `A personal site that publishes like a newsroom: I wanted a résumé that stays alive instead of rotting, so I built an <strong>LLM-assisted publishing loop</strong>. Automated agents draft daily entries and site updates; I review, curate, and merge every change.`,
      contribution: 'Sole engineer: design, architecture, implementation, and deployment.',
      stack: ['Vite', 'Vanilla JS', 'Boaz + A2UI', 'Cloudflare Pages', 'LLM agent tooling'],
      links: [
        { label: 'Visit site', url: 'https://shobyde.com/' },
        { label: 'Case study: how it was built', url: '/posts/2026-10-13-site-kickoff/' },
      ],
      details: {
        architecture: 'Static Vite build deployed to Cloudflare Pages. The daily log is a content store (markdown + a generated index.json) that the client fetches at runtime, so writing never requires a redeploy of logic. The page is set as a working record: a cold blueprint canvas, an ink navigation rail, hairline index tables, and a persistent Ask control that opens Boaz, the in-browser assistant that answers from this site\'s own manifest and facts. A2UI 1.0 surfaces render through the page\'s native elements.',
        decisions: [
          'No framework and no animation library: the interface is CSS transitions plus IntersectionObserver, and the only runtime dependency is Boaz.',
          'The assistant is a navigation instrument, not a chat bubble bolted on: it is in the rail, the hero, and the register, and it can hand back a live A2UI surface instead of a paragraph.',
          'Human-in-the-loop publishing: machine-drafted posts only go live after manual curation, so the log stays trustworthy.',
          'Every animated element has a reduced-motion path, and the generated reading pages stay readable with JavaScript disabled.',
        ],
        diagram: { src: '/assets/diagrams/stack.svg', alt: 'Tech stack diagram: content pipeline, build, and hosting layers of this site' },
      },
    },
    {
      meta: ['COURSEWORK · DIGIPEN', '2012-2013'],
      title: 'C++ physics simulation engines',
      summary: `Built physics-based game engines in C++ as part of the DigiPen game-development program: the ground floor of a year that ended with our cohort taking <strong>3 of the 4 game design awards</strong>.`,
      contribution: 'Engine implementation plus cross-team feedback loops with large groups of developers.',
      stack: ['C++', 'Physics simulation', 'Game design'],
      links: [],
      details: {
        architecture: 'Custom simulation loop with collision response and constraint handling, written from scratch in C++.',
        decisions: [
          'Engines were built from first principles rather than middleware, to learn the math underneath.',
          'Regular cross-team review sessions, giving and receiving product feedback at scale.',
        ],
      },
    },
  ],
  experience: [
    {
      role: 'Software Development Engineer 1-3 / Engineering Manager (IC)',
      org: 'Conversica',
      period: 'Jul 2021 - Present',
      bullets: [
        'Collaborated with product teams to distribute tickets and create technical designs for client-facing changes.',
        'Resolved customer escalations on a dedicated team, working directly with customer support and account managers.',
        'Built tooling to identify and troubleshoot customer escalations faster.',
        'Implemented OAuth authentication for client-facing and backend APIs using AWS API Gateway and Auth0.',
        'Streamlined new-hire engineering onboarding, reducing spin-up time and friction.',
        'Maintained the AWS Redshift data warehouse and its API layer for client-facing reporting.',
        'Partnered with UI and backend teams to implement backend-for-frontend (BFF) patterns, increasing UI team maneuverability.',
        'Owned SMS sending operations and kept them compliant with telecom regulatory requirements.',
      ],
    },
    {
      role: 'Volunteer Teacher: Intro to Computer Science',
      org: 'Local high school',
      period: 'Sep 2022 - Jun 2023',
      bullets: [
        'Taught an introductory CS class first period (7:30-8:25), before my regular workday, for a full school year.',
        'Partnered with IT to install VS Code and configure firewall rules, giving students in a rural community real coding access.',
        'Instructed students with no prior experience in writing programs and planning projects.',
        'Promoted refactoring and upfront consideration of design patterns.',
        'Built an inclusive environment by live-coding with my screen shared, demonstrating that mistakes are part of the process.',
        'Used active-learning techniques (state-machine demos, bug hunts) to teach loop and flow reasoning.',
      ],
    },
    {
      role: 'Software Developer',
      org: 'Intuli',
      period: 'Aug 2014 - Jul 2021',
      bullets: [
        'Led a small group of junior developers: assigned work packages, ran QA procedures, and stepped in on projects when needed.',
        'Supported multi-million-dollar client accounts, handling service requests and product alterations in live production systems.',
        'Administered databases and performed routine maintenance in SQL and on Windows Server.',
        'Delivered both web applications and desktop solutions to keep clients served on whichever platform fit them.',
        'Migrated core technologies to cloud-based solutions, easing distribution and company growth.',
        'Trained external developers on internal tooling and best practices, and supported them ongoing.',
      ],
    },
    {
      role: 'Game Developer',
      org: 'DigiPen (Sno-Isle)',
      period: 'Sep 2012 - Jun 2013',
      bullets: [
        'Created physics-based engines in C++.',
        'Collaborated with large groups of developers and provided product feedback.',
        'Won 3 of the 4 game design awards offered throughout the year.',
      ],
    },
  ],
  skills: [
    { group: 'Cloud & Infra', tags: ['AWS Lambda', 'AWS EC2', 'AWS DynamoDB', 'AWS API Gateway', 'AWS Redshift', 'Terraform'] },
    { group: 'Backend', tags: ['Python', 'Node.js', 'Express', 'PHP', 'Yii', 'C#', 'VB.net', 'C++', 'REST APIs', 'OAuth / RBAC', 'Auth0'] },
    { group: 'Frontend', tags: ['JavaScript', 'HTML', 'CSS', 'jQuery', 'Next.js', 'Vite', 'React Three Fiber', 'Three.js'] },
    { group: 'Data', tags: ['MySQL', 'T-SQL', 'SQL maintenance', 'Windows Server'] },
    { group: 'Practice', tags: ['Agile', 'Project Management', 'QA', 'Mentoring', 'BFF patterns'] },
    { group: 'Other', tags: ['Game Dev (C++ physics)', 'IMS/SMS compliance', 'Client-facing apps'] },
  ],
  contact: {
    email: 'contact@shobyde.com',
    inquiryEmail: 'inquiry@shobyde.com',
    linkedin: 'https://www.linkedin.com/in/sho-byde-556954138/',
  },
};
