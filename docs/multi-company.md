# Running it for more than one company

This repo assumes you run marketing at one company. If you're a fractional leader or an agency running it for several, use one clone per company.

```bash
git clone https://github.com/guerrilla2799/ai-cmo-operator.git acme-cmo
git clone https://github.com/guerrilla2799/ai-cmo-operator.git globex-cmo
```

Each clone gets its own `workspace/`, its own correction log, and its own `.claude/settings.json`. Open a session in the clone for the company you're working on, and only that one.

## Why separate clones

A correction like "say customers, not clients" is right for one company and wrong for the next, and a shared log would apply it to both. Send rules differ too, because each company connects different tools and each clone needs its own send gate check.

Separate clones also keep the data boundary simple. When a company has its own Claude account, its clone runs there. A single folder holding two companies' context would put one company's material in front of the other company's account.

The three companies I ran this with each had their own folder. I'd watch for copying a good paragraph from one company's files into another's, so write each company's files from that company's own sources.

## Your own voice across companies

Some of your corrections are about you, like the words you never use or the way you want a brief laid out. Those apply everywhere. Keep them in a personal note outside any clone, and paste them into each new company's `communication-style.md` and `working-rules.md` at setup.

## The environment variable

The scripts also read `AI_CMO_WORKSPACE`, so one clone could point at different workspace folders. The skills mention it, but the end-to-end tests all ran on the default `workspace/` folder. Use separate clones unless you're willing to test the variable route yourself.

## Updating several clones

Run `git pull` in each clone. Your workspaces aren't tracked, so a pull never touches them. When a template changes, the CHANGELOG says so, and you compare it against each company's filled-in copy by hand.
