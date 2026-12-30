# A Browser Preview Cannot Test a Native App
Tag: ui-direction
Subtitle: Codex Cloud's iPhone preview makes prototyping fast, but a browser rendering of a native app cannot test the runtime you will ship.
---
OpenAI added live iPhone and iPad app previews to Codex Cloud on December 28. In a cloud task you describe an app, ask Codex to show a preview, tap through it in the browser, and ask for changes. There is a private link for opening that preview on your phone. For ChatGPT Plus, Pro and Business accounts with Codex Cloud access, no Xcode setup is required to try it.

The shortened feedback loop is the useful part. The gap is what the loop leaves out. OpenAI's help page says the preview runs "in your browser" without saying what renders it. A write-up on aiseeker.dev notes that Digital Trends compared it to a cloud Xcode simulator, which is the outlet's analogy rather than OpenAI's description. Whatever the implementation, a browser preview of an iPhone app is a different runtime from the app you eventually install. Sensors, notifications and on-device performance cannot be judged there. Build, signing and install still require a Mac with Xcode, TestFlight export is "preview for now," and App Store submission and Xcode project export have no date.

I hit a smaller version of this on Circlosion's Android build. Headless stills and export presets can tell you a lot about layout and signing, and the box has no device or emulator attached, so runtime behaviour like tilt input stays unverified until the APK lands on a phone. A preview that skips the install step is convenient for settling a flow, and it makes that last gap easy to forget.

One detail in OpenAI's demo caught my eye: a "Codex has control" label and a "Take over" button on the preview. That is a control-handoff affordance for a shared session, which fits when the agent and the human can both drive the same screen. It also reads as a remote session product first, with native build still downstream. For UI prototyping I would use it. For anything that touches hardware or needs to ship, I would plan the Mac step from the start.

Sources: https://help.openai.com/en/articles/20001545-using-codex-cloud · https://aiseeker.dev/en/agents/codex-cloud-iphone-app-previews-bedrock-agents/
