"""Load or refresh the portfolio content.

Run: python manage.py seed

It upserts by slug or name, so running it twice changes nothing. Render runs it
on every deploy (see build.sh), so the live site always matches this file.
"""

from django.core.management.base import BaseCommand

from portfolio.models import Project, Skill

PROJECTS = [
    dict(
        slug="hermos",
        title="Hermos",
        category="venture",
        order=1,
        summary="The desktop app my consulting firm runs on. I lead the engineering.",
        business_problem=(
            "Small teams spend their day moving information between tools, and every AI chat "
            "starts from zero. I wanted one place where the people, files, conversations and "
            "decisions for a piece of work stay together, so you can pick it up tomorrow "
            "where you left off."
        ),
        tools_used=(
            "Electron, TypeScript, Next.js, Node.js, PostgreSQL, pgvector, "
            "Cloudflare Access, Docker, n8n, Claude, Codex, Ollama, GitHub Actions"
        ),
        key_features=(
            "Signed Mac app with updates, used by all four partners\n"
            "Separate Work and Personal workspaces\n"
            "Shared projects, tasks, canvas, calendars and conversations\n"
            "Google Workspace connections, read-only where Google allows it\n"
            "A Dev view where we try builds and send feedback"
        ),
        role=(
            "I co-founded the firm and I lead engineering. I decide what we build and how it fits "
            "together. Claude and Codex agents write and review the code, and I approve every merge "
            "and release."
        ),
        challenge=(
            "Trusting code I didn't type. I fixed it with process: every task gets a written "
            "plan and a test that proves it's done, a second agent tries to break it, and "
            "nothing ships until I've tried it."
        ),
        lessons_learned=(
            "Done means a real person used it and I can show it worked. Code existing isn't done."
        ),
        flow="Ask > Load context > Use tools > Review > Save",
        image="portfolio/img/app-canvas.png",
        image_caption="Project canvas · test data",
        demo_url="https://hermosconsulting.com",
        link_note="Private code. This page shows how it works.",
    ),
    dict(
        slug="mark-it-down",
        title="Mark It Down",
        category="mis4322",
        order=2,
        summary="Turns a consultant's discovery notes into a full project spec with AI.",
        business_problem=(
            "Consultants leave discovery calls with messy notes. Scope and acceptance criteria "
            "rarely get written down, so the client and consultant end up disagreeing about what "
            "was promised. Writing a real spec by hand takes hours."
        ),
        tools_used="Django, SQLite, LangChain, OpenAI API, Python",
        key_features=(
            "Each consultant only sees their own projects\n"
            "One click fills every section of a fixed spec template\n"
            "Anything the AI guessed is labeled as an assumption\n"
            "Every requirement can be edited, added or deleted\n"
            "Export is blocked until every Must requirement has a test"
        ),
        role="Built it solo, in increments, with a proposal, design doc and build log.",
        challenge=(
            "Vague input still has to produce a complete document. I made the model answer in "
            "the template's exact structure and mark its guesses."
        ),
        lessons_learned="Structured output is what makes an LLM usable inside a real app.",
        flow="Notes > AI draft > Edit > Ready check > Export",
        image="portfolio/img/markitdown.png",
        image_caption="My projects page",
        link_note="Course repo is private to the class.",
    ),
    dict(
        slug="eligrad",
        title="eligrad",
        category="self",
        order=3,
        summary="I rebuilt Andrej Karpathy's micrograd from scratch, then checked my gradients against PyTorch.",
        business_problem=(
            "I use AI every day, and I wanted to know what's happening underneath. Building "
            "backpropagation by hand was the fastest way to stop treating it like magic."
        ),
        tools_used="Python, PyTorch, NumPy, matplotlib, graphviz, Jupyter",
        key_features=(
            "A Value class that tracks every operation and its gradient\n"
            "Backpropagation through the whole graph in topological order\n"
            "Neuron, Layer and MLP classes on top of it\n"
            "A small training loop with gradient descent\n"
            "Computation graphs drawn with graphviz\n"
            "Gradients checked against PyTorch's autograd"
        ),
        role="Worked through Karpathy's course and wrote my own version, then kept going with PyTorch's official tutorials.",
        challenge=(
            "Getting the chain rule right when one value feeds two places. The gradients have "
            "to add up, not overwrite each other."
        ),
        lessons_learned=(
            "A neural net is a big expression with a loss at the end. Once I built that, PyTorch "
            "tensors, autograd and training loops made a lot more sense."
        ),
        flow="Forward pass > Loss > Backward pass > Update weights",
        github_repo="eli-herman/ai-lab",
    ),
    dict(
        slug="handyman-agents",
        title="Handyman Agents",
        category="course",
        order=4,
        summary="Four n8n agents that turn a web form into a priced, scheduled quote email.",
        business_problem=(
            "A handyman company answers every request by hand: figure out the job, look up the "
            "price, add fees, find a time, write the email. It's slow and prices drift."
        ),
        tools_used="n8n, OpenAI, Google Forms, Google Sheets, Gmail, JavaScript",
        key_features=(
            "Intake agent works out the service from the customer's description\n"
            "Pricing agent reads base price, travel fee and urgency fee from Sheets\n"
            "A Code node adds the total, and another checks every date\n"
            "Scheduling agent picks times inside the urgency window\n"
            "Email agent writes and sends the quote\n"
            "Anything it can't schedule goes to a review inbox"
        ),
        role="Designed, built and tested it for the midterm, then recorded a walkthrough.",
        challenge=(
            "Getting exact prices out of an AI. The pricing agent only reads the three fees from "
            "the sheet, and a Code node adds them in cents. A $120 faucet with a $100 urgency "
            "fee is always $220."
        ),
        lessons_learned="Let the model handle language. Let normal code handle numbers.",
        flow="Form > Intake > Pricing > Code: total > Scheduling > Email",
        github_repo="eli-herman/n8n-handyman-agents",
    ),
    dict(
        slug="langchain-job-agent",
        title="Job Search Agent",
        category="course",
        order=5,
        summary="A LangChain agent that searches live job listings and saves them to Google Sheets.",
        business_problem=(
            "Job hunting means searching the same boards over and over and losing track of what "
            "you found. I wanted to ask in plain English and get a clean list in a sheet."
        ),
        tools_used="Python, LangChain, OpenAI, Adzuna API, gspread, Pydantic, uv",
        key_features=(
            "Chat that remembers the last five exchanges\n"
            "Calls the Adzuna job search API\n"
            "Returns a reply plus a typed list of jobs\n"
            "Updates or adds rows in Google Sheets by Job ID"
        ),
        role="Rebuilt my own n8n job-search workflow in LangChain, node by node.",
        challenge=(
            "The n8n version wrote cells like 'id 5879775725'. I traced it to one Code node and "
            "fixed it in the rebuild."
        ),
        lessons_learned="Rebuilding a no-code workflow in code showed me what every node really did.",
        flow="Chat > Agent > Adzuna search > Jobs > Google Sheets",
        github_repo="eli-herman/langchain-job-agent",
    ),
    dict(
        slug="syllabus-chatbot",
        title="Syllabus Chatbot",
        category="course",
        order=6,
        summary="A chatbot trained on my syllabi that says so when it doesn't know.",
        business_problem=(
            "Finding a due date means digging through five syllabi. A bot can answer in seconds, "
            "but only if it sticks to the files."
        ),
        tools_used="Chatbase, prompt design",
        key_features=(
            "Trained only on uploaded syllabi and course calendars\n"
            "Stays on topic\n"
            "If the answer isn't in the files, it says so and gives the professor's contact"
        ),
        role="Designed the goal, steps and guardrails, then built it in Chatbase.",
        challenge="Writing guardrails tight enough that it says 'I don't know' instead of guessing.",
        lessons_learned="What an agent must not do matters as much as what it does.",
        flow="Question > Search syllabi > Answer or hand off",
    ),
    dict(
        slug="fifth-signal",
        title="The Fifth Signal",
        category="course",
        order=7,
        summary="A movie pitch with posters and character art made in Google AI Studio.",
        business_problem="Pitch a $100 million movie as a team, using AI for the concept, characters and art.",
        tools_used="Google AI Studio, Gemini",
        key_features=(
            "Four students, an overnight AI experiment under Waco's ALICO building\n"
            "Four characters with clear roles\n"
            "One visual style: cold blue light, red alarms, broken screens\n"
            "Three posters and character portraits"
        ),
        role="Co-producer on Team Alpha with Luke Rodgers, Hui Wang and Stella Yue.",
        challenge="Keeping the characters and style consistent across separate generations.",
        lessons_learned="A written style guide works like a spec for an image model.",
        flow="Premise > Characters > Style guide > Posters",
        image="portfolio/img/fifth-signal.jpg",
        image_caption="Maya, 'The Unknown'",
    ),
    dict(
        slug="game-ratings-ml",
        title="Game Rating Classifier",
        category="course",
        order=8,
        summary="Predicts a game's ESRB rating from its content descriptors. 84.2% accurate.",
        business_problem=(
            "Rating games by hand is slow. A model can pre-sort titles so a reviewer starts with a "
            "likely answer."
        ),
        tools_used="Python, scikit-learn, pandas",
        key_features=(
            "1,895 training games, 500 test games, 31 yes/no descriptors\n"
            "k-nearest neighbors (k=11) with Jaccard similarity\n"
            "Predicts Everyone, Everyone 10+, Teen or Mature\n"
            "Exports predictions to CSV"
        ),
        role="Built the model and the evaluation.",
        challenge=(
            "Every feature is true or false, so normal distance doesn't fit. Jaccard compares "
            "shared flags, which fits this data."
        ),
        lessons_learned=(
            "79 of 500 were wrong, and nearly all of those were next-door ratings: Teen vs. Mature "
            "or Teen vs. Everyone 10+."
        ),
        flow="Descriptors > Train > Predict > Score > Export",
        github_repo="eli-herman/game-rating-classifier",
    ),
    dict(
        slug="campus-skillswap",
        title="Campus SkillSwap",
        category="course",
        order=9,
        summary="A Django marketplace where students offer skills and review each other.",
        business_problem=(
            "Students who can tutor or design have nowhere simple to offer it. Students who need "
            "help don't know who to ask."
        ),
        tools_used="Django, Python, SQLite, GitHub Actions, PythonAnywhere",
        key_features=(
            "Accounts with sign up, log in and log out\n"
            "Search skills by title or category\n"
            "Edit and delete only your own posts\n"
            "Star ratings and reviews\n"
            "Tests run on every push"
        ),
        role="Built, tested and deployed the whole app.",
        challenge="Making sure nobody can edit someone else's post, even by typing the URL.",
        lessons_learned="Django hands you auth and admin. Permissions and tests are the real work.",
        flow="Sign up > Post > Search > Review",
        github_repo="eli-herman/campus-skillswap",
        demo_url="https://eherman234.pythonanywhere.com",
    ),
]

SKILLS = [
    # (category, name, where I used it)
    ("ai", "PyTorch", "Learning now · eligrad"),
    ("ai", "Neural networks & backprop", "eligrad"),
    ("ai", "scikit-learn", "Game Rating Classifier"),
    ("ai", "LangChain", "Job Search Agent · Mark It Down"),
    ("ai", "LangGraph", "Local agent harness"),
    ("ai", "Agent harness design", "Hermos"),
    ("ai", "RAG & vector search", "Hermos"),
    ("ai", "OpenAI & Anthropic APIs", "Hermos · Mark It Down"),
    ("ai", "Local models (Ollama)", "Hermos"),
    ("ai", "MCP servers", "Hermos"),
    ("ai", "n8n agents", "Handyman Agents · Hermos"),
    ("ai", "Prompt & guardrail design", "Syllabus Chatbot · Handyman Agents"),
    ("lang", "TypeScript", "Hermos"),
    ("lang", "Python", "Coursework · eligrad · this site"),
    ("lang", "JavaScript", "n8n Code nodes · this site"),
    ("lang", "SQL", "Hermos"),
    ("app", "React", "Hermos"),
    ("app", "Next.js", "Hermos"),
    ("app", "Electron", "Hermos desktop app"),
    ("app", "Tailwind CSS", "Hermos"),
    ("app", "React Native & Expo", "Mobile app"),
    ("app", "UI design", "Hermos design system"),
    ("data", "Django", "SkillSwap · Mark It Down · this site"),
    ("data", "Node.js", "Hermos"),
    ("data", "PostgreSQL", "Hermos"),
    ("data", "pgvector", "Hermos"),
    ("data", "ChromaDB", "Hermos"),
    ("data", "Firebase", "Mobile app"),
    ("data", "pandas & NumPy", "Coursework · eligrad"),
    ("data", "Data modeling", "Hermos · MIS"),
    ("data", "REST APIs", "Hermos · Job Search Agent"),
    ("ops", "Docker", "Hermos"),
    ("ops", "Linux", "Hermos servers"),
    ("ops", "GitHub Actions", "Hermos · SkillSwap"),
    ("ops", "Cloudflare Access & Tunnel", "Hermos"),
    ("ops", "Playwright, Vitest & Jest", "Hermos · Mobile app"),
    ("ops", "Semgrep, CodeQL & Trivy", "Hermos security review"),
    ("ops", "Secrets encryption (SOPS)", "Hermos"),
    ("ops", "Threat modeling", "Hermos"),
    ("biz", "Systems analysis & design", "MIS"),
    ("biz", "Discovery & scoping", "Hermos Consulting · Mark It Down"),
    ("biz", "Project management", "Hermos"),
    ("biz", "Financial modeling", "Coursework"),
    ("biz", "Excel", "Coursework"),
    ("biz", "Technical writing", "Specs, READMEs, build logs"),
]


class Command(BaseCommand):
    help = "Load or refresh the portfolio's projects and skills."

    def handle(self, *args, **options):
        for data in PROJECTS:
            data = {"github_repo": "", "demo_url": "", "image": "", "image_caption": "",
                    "link_note": "", **data}
            Project.objects.update_or_create(slug=data["slug"], defaults=data)
        Project.objects.exclude(slug__in=[p["slug"] for p in PROJECTS]).delete()

        for order, (category, name, where_used) in enumerate(SKILLS):
            Skill.objects.update_or_create(
                name=name,
                defaults=dict(category=category, where_used=where_used, order=order),
            )
        Skill.objects.exclude(name__in=[s[1] for s in SKILLS]).delete()

        self.stdout.write(self.style.SUCCESS(f"{len(PROJECTS)} projects, {len(SKILLS)} skills loaded."))
