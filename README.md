# Operator: who should we ring next?

> **Who should the sales team ring next?** A simple queue finds 24% more yeses with the same number of real calls.

**A sales team can only make so many calls. Which lead should get the next one, and when should you stop trying?** This project tests that on 105,754 real sales calls, then uses the answer to run a small outreach plan for a caller identity product.

**[Take the night shift](https://harshpaswanpro.github.io/next-call-exchange/)** (works on a phone too)

![Tour of the 3D telephone exchange](assets/tour.gif)

## The short version

- I replayed the calls a bank made to 41,188 people, allowing only half of the real calls each month. Only the order of the calls changed.
- **The queue found 2,032 yeses in 14,116 calls. Working down the list found 1,633.** That is 24% more. When I redraw the months at random, the gain is mostly between 18% and 32%.
- It won in 18 of 19 months and lost in one.
- **Or make fewer calls:** the queue needed 10,390 calls to reach the same 1,633 yeses, which is 26% fewer.
- **Most of the gain is one habit: ring people who said yes before, first.** That alone gets 1,993. Ranking the tries as well adds a little, but that extra could be luck.
- A fourth try is worth less than a usual call, and later tries are worth less still.

![Yeses found by five calling rules](assets/calls.png)

| Rule | 7,054 calls | 14,116 calls | 21,176 calls |
|---|---:|---:|---:|
| **Next-call queue** | **1,206** | **2,032** | **2,743** |
| Best group first | 1,199 | 1,993 | 2,730 |
| One try each, then repeat | 832 | 1,727 | 2,570 |
| Down the list, stop after 3 | 873 | 1,676 | 2,490 |
| Down the list | 841 | 1,633 | 2,385 |

## Three rooms to visit

| Room | What you do there |
|---|---|
| **Switchboard** | 48 real people and 40 calls. Plug a cord into a lamp to ring that person. Then see how the queue did with the same people. |
| **Proof** | Five glass valves fill with the yeses each rule found. Change how many calls the team may make. |
| **Companies** | Flip through 19 large lenders and decide which are worth ringing. Each good one comes with an email and a phone opener. |

## How much each try is worth

1.00 is a usual call in the same month.

| Try | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 or later |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Worth | 1.04 | 1.10 | 1.09 | 0.90 | 0.74 | 0.77 | 0.65 | 0.41 |

## Made for the person doing the outreach

The example product is caller identity for businesses, which is what Truecaller for Business sells. A survey by Kantar for Truecaller and Tata Tele Business Services found that [79% of businesses say customers avoid calls from numbers they do not know](https://www.businesstoday.in/amp/technology/news/story/79-of-indians-avoid-unknown-business-calls-creating-new-challenge-for-brands-report-541499-2026-07-08). Large lenders in India also [had to move service calls to 1600 numbers by 1 February 2026](https://www.outlookbusiness.com/news/trai-sets-firm-deadlines-for-bfsi-entities-to-adopt-1600-series-for-service-transactional-calls), so they have a fresh reason to talk about it.

| File | What it holds |
|---|---|
| [playbook/crm_import.csv](playbook/crm_import.csv) | 19 companies, qualified, with a reason, first email, LinkedIn note, call opener and next action date |
| [playbook/outreach_tracker.xlsx](playbook/outreach_tracker.xlsx) | Lead sheet, call log and live results. It works out the next contact date and shows demos booked by try |
| [playbook/OUTREACH.md](playbook/OUTREACH.md) | How to qualify a lead, the five contacts, answers to common pushback and the weekly report |

The companies come from the Reserve Bank's [2026-27 list of Upper Layer lenders](https://www.rbi.org.in/scripts/FS_PressRelease.aspx?prid=63301). 14 lend to the public, so they fit. Five lend to projects or hold shares, so they are left out. **Nobody has been contacted**, and some may already be customers.

## Run it

```
pip install -e ".[dev]"
exchange test                              # compare the five rules
exchange next Asha:1:1 Ravi:3:4 Meera:2:2  # put your own leads in calling order
exchange leads                             # which companies qualify, and why
exchange report --start 2027-01-04         # rebuild the results, chart, page, CRM file and workbook
pytest -q
```

In `exchange next`, each lead is name, group and try. The groups are 1 said yes before, 2 spoke before, 3 new on mobile, 4 new on landline. Settings are in [config.yml](config.yml).

## How the test works

1. Each person has a group, the number of calls the bank made to them, and the answer on the last call.
2. The bank changed whom it rang over time. In 2008 about 5% of people said yes, and in some later months over half did. So each call is compared with the average call of **its own month**, never across months.
3. Each month is tested with weights learned only from earlier months. Calls before March 2009 are used only for learning.
4. A rule may never ring someone more often than the bank really did, because the records cannot say what would have happened.
5. Age, job, marriage and debt are in the original data. I left them out on purpose. Call length is left out too, because you only know it after the call.

## What this cannot tell you

- These are calls from a **Portuguese bank to the public, 2008 to 2010**. Sales calls to businesses in India may behave differently. The tracker collects results by try, so a team can check the rule on its own calls.
- The bank decided when to stop ringing each person. Someone it dropped after two calls might have said yes on the fifth.
- The queue is only a little better than ringing the best group first, and that difference is not proven.
- One shift in the game is small, so luck matters. In June 2010 working down the list beats the queue.

## Data

Moro, S., Rita, P., and Cortez, P. (2014). [Bank Marketing](https://doi.org/10.24432/C5K306), UCI Machine Learning Repository, CC BY 4.0. `data/calls.csv` keeps four columns of it. `exchange prepare` rebuilds the file from the original download.

This is an independent student project, built with AI assistance. It is not connected with Truecaller or any company named here.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.
