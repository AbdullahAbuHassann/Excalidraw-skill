# Excalidraw Diagram Skill

Turn plain English descriptions into beautiful diagrams — no design skills needed. Just tell your AI coding tool what you want and it builds the diagram for you.

**Works with:** [Claude Code](https://docs.anthropic.com/en/docs/claude-code), [OpenCode](https://github.com/nicepkg/OpenCode), or any coding agent that supports skills.

## What Does It Do?

You describe a diagram in plain English. The AI builds it — shapes, arrows, colors, layout, everything. Then it checks its own work, fixes any visual issues, and gives you the final file.

**Example:** You say *"Show me how a user logs in, the server checks their password, and sends back a token"* — and you get a polished diagram, not a mess of boxes.

## How to Set It Up (Step by Step)

### Step 1: Download the skill

Go to [this GitHub page](https://github.com/AbdullahAbuHassann/Excalidraw-skill) and click the green **"Code"** button, then **"Download ZIP"**. Unzip the folder somewhere you can find it.

Or if you're comfortable with a terminal:
```
git clone https://github.com/AbdullahAbuHassann/Excalidraw-skill.git
```

### Step 2: Put it in the right place

Inside whatever project folder you're working in, create this path if it doesn't exist:

```
your-project/
  .claude/
    skills/
```

Then copy the downloaded folder into `.claude/skills/` and rename it to `excalidraw-diagram`. Your structure should look like:

```
your-project/
  .claude/
    skills/
      excalidraw-diagram/
        SKILL.md
        README.md
        references/
          ...
```

### Step 3: Set up the renderer

Open your coding tool (Claude Code, etc.), point it at your project folder, and just say:

> "Set up the Excalidraw diagram skill renderer by following the instructions in SKILL.md."

It will handle the rest automatically.

## How to Use It

Once it's set up, just ask for a diagram in plain English. Examples:

- *"Create an Excalidraw diagram showing how a user signs up, gets a confirmation email, and activates their account"*
- *"Make a diagram of our app's architecture — frontend talks to API, API talks to database and cache"*
- *"Diagram the steps of a pull request: branch, commit, open PR, review, merge"*

The AI reads the skill, builds the diagram, renders it to check for issues, fixes anything that looks off, and delivers the final `.excalidraw` file.

You can open `.excalidraw` files at [excalidraw.com](https://excalidraw.com) for free.

## Want Different Colors?

Open `references/color-palette.md` inside the skill folder and change the colors to whatever you want. Every diagram will follow your new palette.

## What's Inside

```
excalidraw-diagram/
  SKILL.md              — The brain: tells the AI how to design diagrams
  references/
    color-palette.md    — Colors (edit this to customize)
    element-templates.md — Shape templates
    json-schema.md      — Diagram file format reference
    render_excalidraw.py — Turns diagrams into images for checking
    render_template.html — Helper for rendering
    pyproject.toml      — Python setup stuff (you don't need to touch this)
```
