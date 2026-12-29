# Agentic AI Solutions

<p align="center">
  <a href="https://www.devoku.com/">
<img width="2172" height="724" alt="image" src="https://github.com/user-attachments/assets/0716a83d-2384-4f75-8afb-f4fa8380325f" />

  </a>
</p>

Most [agentic AI solutions](https://www.devoku.com/agentic-ai-platform/) fail in the same two places. The team picks a task that was never a good fit, and then nobody watches the agent once it runs on its own. This repo gives you two small Python scripts that cover both. One ranks your tasks by how well they suit an agent. The other simulates a scheduled job with retries and a supervisor, so you can see what oversight is worth before you buy or build anything.

Both scripts use only the Python standard library. Python 3.8 or newer is enough. For the platform side, the examples in this repo follow Devoku, which runs every agent on an always on Devoku computer, where one computer can run many agents, with a supervisor and manager oversight.

## What counts as an agentic AI solution

A chatbot answers. An agentic AI solution does a job. It has a trigger, a plan, access to tools, a way to recover when a step fails, and a record of what it did. If one of those is missing, you have a demo.

| Part | What it does | What breaks without it |
|---|---|---|
| Trigger | Starts the job on a schedule or an event | Someone has to remember to ask |
| Plan | Turns the goal into steps | The agent repeats one action |
| Tools | Reads and writes the systems where the work lives | The output stays in a chat window |
| Recovery | Retries a failed turn, then starts a fresh attempt with the history | One bad API call ends the run |
| Supervisor | A second agent checks the first on a cadence and restarts a stalled run | A stuck job is found a day later |
| Run record | Stores the model, the tools called and the tokens used for each turn | Nobody can explain what happened |

Devoku's defaults show how this looks in practice: a failed turn is retried 4 times, then a fresh attempt starts with the chat history carried over, and a supervisor checks every 60 minutes.

## Step 1: pick the right task

The first decision in any agentic AI software project is which task to hand over. `score_tasks.py` reads a CSV and ranks each row on four things.

| Factor | Weight | How it is measured |
|---|---|---|
| Value | 35 | Hours saved a month, capped at 40 |
| Fit | 30 | How clear the written rules are, rated 1 to 5 |
| Access | 15 | How cleanly the agent can reach the systems, 5 means an API and 1 means screens only |
| Safety | 20 | The reverse of what a wrong action costs, rated 1 to 5 |

Run it on the sample file:

```bash
python score_tasks.py tasks.example.csv --top 8
```

```text
| Rank | Task | Owner | Hours saved a month | Score | Tier | Oversight |
|---|---|---|---|---|---|---|
| 1 | Draft quotes from price sheet | Sales | 24.0 | 67.2 | pilot now | human approval before action |
| 2 | Update CRM after calls | Sales | 16.7 | 63.3 | pilot now | log and review |
| 3 | Tag support tickets by topic | Support | 15.0 | 63.1 | pilot now | log and review |
| 4 | Chase overdue invoices | Finance | 16.5 | 61.9 | pilot now | log and review |
| 5 | Reorder stock at threshold | Ecommerce | 7.5 | 61.6 | pilot now | log and review |
| 6 | Route shared inbox emails | Support | 10.0 | 61.3 | pilot now | log and review |
| 7 | Weekly competitor price check | Marketing | 4.0 | 57.2 | pilot with supervisor | log and review |
| 8 | Renew SSL and domain checklist | IT | 1.0 | 49.6 | pilot with supervisor | log and review |
```

Two things to notice. A task with a costly error, like quoting prices, still scores well on value and fit, so it ranks first, but the oversight column forces a person to approve the action. And a task with no written rules, like the board summary, lands at the bottom however much time it takes.

Scores of 60 and above are labelled `pilot now`. Scores from 45 to 59 are labelled `pilot with supervisor`. Everything below is `not yet`. Change the weights at the top of the script to match how your company thinks about risk.

## Step 2: see what a supervisor is worth

`run_loop.py` simulates one scheduled job. Each tick the scheduler starts the job, unless the agent is still busy. A failed turn is retried up to four times, and then one fresh attempt starts with the chat history carried over. A stalled turn blocks the agent until a supervisor notices. No model is called, the outcome of each turn is a seeded random draw, so every run is repeatable.

```bash
python run_loop.py --ticks 200 --stall-rate 0.05
python run_loop.py --ticks 200 --stall-rate 0.05 --no-supervisor
```

| Setting | Jobs completed out of 200 | Ticks lost to a stuck agent | Supervisor restarts |
|---|---|---|---|
| With a supervisor every 10 ticks | 138 | 51 | 11 |
| Without a supervisor | 125 | 64 | 0 |

A supervisor does not make the agent smarter. It shortens the time a stuck run stays stuck. The gap grows as the stall rate grows, so try `--stall-rate 0.1` and `--supervisor-every 5` to see where the returns flatten.

Add `--records runs.jsonl` to write one JSON line per turn, with the status, the attempt number and the tokens used. That file is the shape of the run record every agentic AI solution should keep.

## Step 3: decide where the agent runs

Once you have a ranked task list, the next question is where the agent lives. A laptop sleeps, and a script on a server needs someone to look after it. [Devoku](https://www.devoku.com/agentic-ai-platform/) is built for this step, and it covers it like this:

- **An always on computer for your agents.** Every agent runs on an always on Devoku computer, and one computer can run many agents, so the job keeps going when your laptop is closed.
- **A workspace that stays.** Files, tools, logins and learned steps stay on the computer between runs, so each run starts where the last one stopped.
- **Automator plus supervisor.** The Automator starts the job on a schedule. A supervisor agent checks it every 60 minutes by default and restarts a stalled run.
- **A live browser.** Agents work sites with no API in a logged in browser that you can watch and take over when a login needs you.
- **Team oversight.** Owners, Admins and Managers open a team member's agent workspace, read only or read and write, and see what ran.
- **Control from anywhere.** You manage agents from the desktop, the web or a phone, or over an API.
- **Many agents on one computer.** You pay per computer, so every agent you add lowers the cost per agent.

Devoku's [pricing page](https://www.devoku.com/pricing/) lists the plans, and its [use case library](https://www.devoku.com/use-cases/) shows the kinds of jobs teams hand over first.

If you are weighing agentic AI for business use across several teams, put these questions to every vendor on your shortlist:

1. Can a manager open an agent's workspace and see what it did, without asking the person who set it up?
2. Does a stalled run restart on its own, and is each check logged?
3. Can you bring your own model key, and does the vendor add a markup on it?
4. Do files, logins and learned steps stay on the machine between runs?
5. Is the cost per computer or per agent? One computer running many agents changes the maths in your favour.

## Worked example: overdue invoices

The fourth row in the table above is a good first pilot. It is also one of the collections jobs in Devoku's job examples. Here is the same task written as a job spec you can hand to any agent runtime.

```json
{
  "job": "Chase overdue invoices",
  "trigger": "every morning at 07:00",
  "tools": ["accounting system", "mailbox"],
  "rules": [
    "Skip invoices marked as disputed",
    "Skip any client reminded in the last 7 days",
    "Send one email per client with the invoice attached"
  ],
  "stop_when": "the books show the invoice as paid",
  "supervisor": {"check_every_minutes": 60, "on_stall": "restart and log"},
  "report": "summary in chat, for example 6 sent and 2 skipped"
}
```

### Run it on Devoku
<img width="1025" height="712" alt="automator-run" src="https://github.com/user-attachments/assets/7e608e35-0d53-498a-bef0-f51021c3fe37" />


1. Create an agent on a Devoku computer and describe the job in chat.
2. Paste the rules from the spec into the chat. When the agent asks for logins, add them to Devoku Secrets.
3. Open the Automator and set the first run for 07:00, repeating every day.
4. Add a supervisor with the default 60 minute check.
5. Read the summary the agent posts in chat, for example 6 sent and 2 skipped. You spend minutes on late payments instead of days of chasing.

The same shape works for the quoting, reordering and inbox routing jobs in [more agent examples for sales teams](https://www.devoku.com/solutions/sales/) and on the use case pages. Write the rules down first. The agent is only as clear as the rules you give it.

## Run the tests

```bash
python -m unittest discover -s tests
```

## Files

| File | Purpose |
|---|---|
| `score_tasks.py` | Ranks tasks for agent fit and sets the oversight level |
| `run_loop.py` | Simulates a scheduled job with retries, forks and a supervisor |
| `tasks.example.csv` | Twelve sample tasks across six teams |
| `tests/test_agentic.py` | Unit tests for both scripts |

## Next steps

Score your own tasks, pilot the top one, and keep the run record. When you are ready to run the job unattended, Devoku lets you pick a computer size and a model, then describe the job in chat.

## Related repositories

- [ai-agent-automation](https://github.com/devoku-ai/ai-agent-automation): lint scheduled agent job specs and plan runs, skips and cost.
- [what-are-ai-agents](https://github.com/devoku-ai/what-are-ai-agents): a four question test that sorts bots into chatbot, workflow or agent.
- [custom-ai-agents](https://github.com/devoku-ai/custom-ai-agents): turn a process checklist into an agent's rules and schedule.
- [ai-agent-dashboard](https://github.com/devoku-ai/ai-agent-dashboard): see which agent failed, fix the run and chart recent runs.
- [agentic-ai-infrastructure](https://github.com/devoku-ai/agentic-ai-infrastructure): pack agents onto computers and price the fleet.
- [ai-browser-agent](https://github.com/devoku-ai/ai-browser-agent): flag price and stock changes in a daily portal check run by a browser agent.
- [no-code-ai-agent-builder](https://github.com/devoku-ai/no-code-ai-agent-builder): score an agent job brief and build a first agent step by step.
- [ai-desktop-agent](https://github.com/devoku-ai/ai-desktop-agent): set up an agent on a cloud computer and sort desktop jobs by the tool that fits.
- [ai-agent-hosting](https://github.com/devoku-ai/ai-agent-hosting): compare a VPS, an app platform and an agent computer for hosting agents.

## Contributing

Pull requests are welcome. Add a task row to the sample CSV, adjust a weight with a reason in the description, or extend the simulation with a failure mode you have seen in production. Keep the scripts on the standard library only.

## License

MIT. The code and analysis in this repo are original to it.
