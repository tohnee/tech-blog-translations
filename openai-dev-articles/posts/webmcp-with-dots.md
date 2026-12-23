---
title: "Web-based agent collaboration with dots | OpenAI Developers"
date: 2026-12-21
source: https://developers.openai.com/blog/webmcp-with-dots/
crawled: 2026-12-23
---

As people delegate more tasks to proactive assistants, your site’s agent might hear from a customer one day and their [dot](https://learn.chatgpt.com/docs/dots) the next. For example, someone browsing an e-commerce store might ask, “Is this in stock?” If the answer is no, they can tell their dot, “Check again tomorrow and buy it if the price hasn’t changed.”

If you own a site, what does your agent need to remember about that first visit? When the dot comes back, your agent can check today’s price and availability. But the dot also needs the price the customer saw yesterday to know whether it can place the order or needs to ask first.

As an example, we’ll look at how a dot and a site’s agent use WebMCP to book an appointment over two visits.

## What each agent knows

The dot knows when the customer can make it to an appointment and whether they’re willing to pay a fee. Your site’s agent can check which times are still open and what they cost. The two agents can also work together to resolve a billing question or get an insurance quote.

| Customer request | Business goal | How your site’s agent helps |
| “Book me a time Thursday after 5 if there’s no fee.” | Fewer abandoned requests | Saves the request so the customer’s assistant can check again if Thursday is full. |
| “Can you help me with a charge I don’t recognize?” | Faster support | Routes the case to the right team with a summary of what the customer has already tried. |
| “Get me a handful of auto insurance quotes for my new DeLorean.” | Faster quoting | Gathers the information insurers need to quote a policy. |

## What to save and what to check again

If you’ve ever refreshed a booking page hoping for a cancellation, you might add one more sentence to the first request in the table.

> Book me an appointment this Thursday after 5 p.m. if there’s no fee. If nothing’s open, try again tomorrow.

Your posted hours tell the dot that you take appointments on Thursday evenings. If you use [robots.txt](https://www.rfc-editor.org/rfc/rfc9309.html), make sure crawlers can read that page.

For *this* Thursday, though, the dot needs to know what’s still open. It follows the link to your booking page, where your agent can check the live schedule.

### How a reply helps an agent decide whether to try again

If you called the office and heard “No evening appointments,” you’d probably ask whether they meant this Thursday or every Thursday. Your agent can spare the dot that follow-up. “This Thursday evening is full” tells it that a cancellation could change the answer.

The customer has already asked the dot to try again tomorrow. If your agent saves the conversation, the dot can come back and ask, “Any openings now?”

Figure 1. In this scripted browser test, the dot checks twice through WebMCP
and books on the customer’s terms.

### When an agent needs to ask for approval again

The next day, the customer’s dot passes back the conversation ID your agent returned on the first visit. Your site verifies that the dot can access the saved request, and your agent checks the schedule again. A 6 p.m. appointment has opened up with no fee, so your agent sends back a booking link.

At checkout, your site verifies that the customer authorized the dot to book on those terms. If a fee now applies, the dot asks for approval. Even when the terms match, your site or the [dot’s settings](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot) may require confirmation. Once the dot books, it sends the customer the confirmation. If it retries, your site returns the same booking.

## Where WebMCP fits

The proposed [WebMCP](https://webmachinelearning.github.io/webmcp/) browser API lets a site offer [tools to compatible assistants](https://developers.openai.com/codex/webmcp). In this example, we give the dot a single tool, `message_agent`, that puts it in touch with the same agent a customer would reach through chat.

That lets the site’s agent decide when to check the schedule and when to involve the booking service. The dot can ask about Thursday without knowing anything about how the site stores appointments.

Figure 2. Your site’s agent chooses which services to use. Your booking
service checks what the customer authorized.

### How agents pick up where they left off

There’s a reason we make `conversation_id` optional when we [register the WebMCP tool](https://developers.openai.com/codex/webmcp#add-webmcp-to-your-website). The first time the dot calls `message_agent`, it doesn’t have one yet. In the demo, `/api/chat` returns `c42` with the first reply.

The next day, the dot sends `c42` along with “Any openings now?” The ID tells your server which conversation to look up. The server still has to verify that the dot can access it. With the original request in front of it, your agent knows that “any” means “this Thursday after 5 p.m. if there’s no fee.”

## What completion rates miss

Suppose the dot heard “No evening appointments,” concluded that the office always closes at 5, and never came back. In your booking data, that first visit would look exactly like the one in the demo.

That’s why we’d want to watch a dot try the task on the site as it works today. The completion rate tells us how often it succeeds. Reading the conversation helps us pinpoint where it got stuck.

We’d try an A/B test with WebMCP added just for that exchange. Registering a tool doesn’t guarantee an assistant will use it, so it’s worth checking in the dot’s browser. Can it find the tool, call it, make sense of the reply, and follow up?

For this example, we’d look at the share of customers who found no openings on their first visit but booked within a week. How does that number compare for customers whose assistants followed up and those whose assistants didn’t?

The customer asked the dot to book only if there was no fee. If a fee appeared at checkout and the dot booked without asking, we’d count that as a failure even though the site recorded a booking. We’d also check that a retry didn’t lead to a duplicate booking or charge.

You can [add WebMCP to your site](https://developers.openai.com/codex/webmcp#add-webmcp-to-your-website) and still have your agent answer “Any openings now?” with “What day were you looking for?”

Give your agent the original request and access to the live schedule, and it can say, “Thursday at 6 just opened up, and there’s no fee.”

If you’re wondering where to start, look for the places on your site where you tell people to “check back later.” What does your agent need to remember so a dot can pick up where the customer left off?

To learn more about dots, visit our [dots training page](https://learn.chatgpt.com/training/dots).
