# Generative UI Moves the Frontend Into a Contract
Tag: ui-direction
Subtitle: Generative UI moves the frontend from designing screens to designing the contract an agent fills in.
---
The interesting part of the generative UI pitch is not that models will draw screens. It is that the frontend stops owning layout and starts owning a narrower thing: the vocabulary of components an agent is allowed to compose, plus the guards on what it can put in them. That is a real shift, but it is a shift in who owns the contract, not a disappearance of frontend work. Someone still has to define the component set, the props schema, the approval boundaries, and the fallback when the model picks a composition that does not make sense. The risk is that teams read "generative UI" as "less frontend" and ship a chat box with ad hoc rendering glued on, which is the opposite of the pattern. The pattern only pays off when the generative layer sits on top of a typed, reusable component library. Everything else is a demo.

Source: https://x.com/Saboo_Shubham_/article/2062220865643982875
