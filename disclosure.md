# Disclosure

**What I did.** I picked the dataset, the decision and the target, made the final call on the five decisions, wrote the step lists, checked every step's output, and ran the app myself. I wrote out each step as a numbered list first (planning them with Claude in chat), gave them to Claude Code one step at a time, and checked what came back against the numbers I expected before moving to the next step.

**What the agent did.** Claude Code wrote the notebook and app code from those steps and set up the docs from the notebook output. Each markdown sentence above a notebook cell is the step it was given.

**Where the agent was wrong.** Its first cleaning rules had two steps that don't apply to City Hotel rows (meal "Undefined" and negative rates). Some figures were off: the next-highest rate (€451.50, really €510) and the walk-cost range (€246–€407, really €265–€388 at the app's 0.05 steps). These were caught when every number was rechecked and printed in the notebook.

**Where I overrode it or changed course.** When Claude Code offered to add scaling to the boosting model, I kept it out, since tree models don't need it. I also changed three things from my checkpoint. Country is out, because it's confirmed at check-in (AUC goes from 0.799 to 0.846 with it, which is leakage). Deposit type is in, because it's set at booking. The walk cost went from €105 to €311, because €105 was one night against a full stay; at €105 the model would resell 69.8% of bookings.