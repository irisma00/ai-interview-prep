# Communicating results

## How do you explain a statistical result to people without a technical background?
<!-- id: stat-communication | related: stat-confidence-interval, stat-p-value, stat-ab-testing -->

Lead with the decision, then the size of the effect in units people use, then how sure you are. Leave the method for last or for an appendix. Fit the detail to the audience: a director needs the impact and the risk, an engineer needs the definitions and edge cases.

- Say "8 more buyers per 1,000 visitors", not "a lift of 0.008".
- Give a range instead of a p-value.
- Use one chart per message, with the message as its title.
- Say what the data does not show.

**Example:** Each version of a page gets 10,000 visitors. 4.0% buy on the old one and 4.8% on the new one, with p = 0.006. Instead of "we reject the null", say: "The new page brought about 8 more buyers per 1,000 visitors. The true gain is probably between 2 and 14. I recommend launching it and checking again in a month."

**Mock interview:**

**Interviewer:** Your test gave p = 0.006 and a lift of 0.8 points. Tell our sales director.

**Candidate:** "The new page sells better. For every 1,000 visitors, we got about 8 more buyers. The true number could be as low as 2 or as high as 14. I suggest we launch it."

**Interviewer:** The director asks if you are sure.

**Candidate:** "Fairly sure, not certain. If the page made no difference, we would see a gap like this only about 6 times in 1,000. The risk of launching is low, and we can switch back."

**Interviewer:** What if the result does not support what they want?

**Candidate:** I say it plainly and early. Then I say what we learned and what would change the answer, such as a longer test or a different audience. I do not search for a subgroup that looks good.

**Interviewer:** How do you know they understood?

**Candidate:** I ask what they plan to do next. If the plan does not match the result, I explained it badly.
