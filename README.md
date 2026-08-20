# My Calendar

A modern calendar application built with **Streamlit**, **SQLite**, and **Python** with AI integration via **Claude Desktop**.  
Designed for personal use to efficiently manage tasks, lectures, exercises, exams and projects, plus a week-based to-do checklist, with features like weekly repeats and visual timeline views.

## Features

- **Interactive Calendar** - Weekly and daily views with visual event timeline, side-by-side layout for overlapping events, and a distinct color per event type
- **Multiple Event Types** - Tasks, Lectures, Exercises, Exams and Projects
- **Weekly Repeats** - Automatically schedule recurring events
- **To-Do List** - A checklist grouped by subject, scoped to the week you're viewing (not a fixed date), so you can look back at what you got done last week or plan ahead for a future one
- **Full CRUD** - Create, read, update, and delete events and to-dos
- **AI Integration** - Manage calendar events and to-dos through Claude Desktop
- **Storage** - SQLite database

## Project Structure

- `app.py` - Streamlit app entry point
- `mcp_server.py` - MCP server entry point (used by Claude Desktop)
- `models/` - Data classes (Task, Lecture, Exercise, Project, Exam, Todo)
- `database/` - SQLite persistence layer
- `ui/` - Streamlit views (calendar, add/update event forms, to-do list)

## Quick Start

### Prerequisites
- [uv](https://docs.astral.sh/uv/) for Python package management
- [Claude Desktop](https://claude.ai/download) for MCP server integration (optional)

### Setup for the application

Clone the repository:
```bash
git clone https://github.com/Erling-Fjelstad/MyCalendar.git
cd MyCalendar
```

Run the streamlit application:
```bash
uv run streamlit run app.py
```

### Setup the mcp-server:

Open the Claude desktop config file for macOS/linux:
```bash
code ~/Library/Application\ Support/Claude/claude_desktop_config.json
```
or for Windows:
```bash
code $env:AppData\Claude\claude_desktop_config.json
```

Paste this into the config file for macOS/Linux:
```bash
{
  "mcpServers": {
    "myCalendar": {
      "command": "uv",
      "args": [
        "--directory",
        "/ABSOLUTE/PATH/TO/PARENT/FOLDER/MyCalendar",
        "run",
        "mcp_server.py"
      ]
    }
  }
}
```
or for Windows:
```bash
{
  "mcpServers": {
    "myCalendar": {
      "command": "uv",
      "args": [
        "--directory",
        "C:\\ABSOLUTE\\PATH\\TO\\PARENT\\FOLDER\\MyCalendar",
        "run",
        "mcp_server.py"
      ]
    }
  }
}
```

Now you can open Claude Desktop and use the available tools.