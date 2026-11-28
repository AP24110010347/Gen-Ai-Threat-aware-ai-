# ThreatAware AI: Generative Security-Awareness Training Visual Tool

## 1. Problem

Security-awareness teams need engaging visuals for phishing and threat-education training. Commissioning a custom illustration for every scenario (a fake invoice email, a smishing text, a tailgating situation) is slow and expensive, so training content often goes stale or stays text-heavy. Engaging visuals help trainees remember warning signs, which is the goal of awareness programs.

## 2. Objective

Build a tool that generates threat-awareness training visuals from short scenario descriptions using a diffusion-based image model. The tool should:

- scale content production for training teams,
- keep every output clearly fictional and labelled as training material,
- refuse requests that would give real attack capability, and
- teach the warning signs alongside each image.

## 3. Approach

The system has five stages: a safety screen, prompt construction, image generation, annotation, and a user interface.

**Scenario catalogue.** Six common threats are defined, each with a scene description and a list of warning signs. Pairing every image with the signs it illustrates turns a picture into a teaching aid.

**Prompt construction.** The prompt combines a style preset (flat vector, comic, or photographic), the scenario scene, and optional user detail. A fixed suffix asks for fictional, unbranded products and empty space for a caption. A negative prompt bans real logos, legible text, watermarks, and identifiable faces. Diffusion models often render text badly, and readable text on a fake "bank" email could look like a real lure, so text is excluded from the image.

**Backends.** A single `ImageBackend` interface allows swapping models without touching the rest of the code. The three implementations are an offline placeholder for demos and testing, a hosted image API, and local Stable Diffusion XL. Using an interface like this lets a team start on a laptop and move to a GPU server or a managed API later.

**Annotation.** Each output gets a red banner reading "TRAINING EXAMPLE - FICTIONAL SCENARIO" and a numbered legend of warning signs. The banner stops a generated image being passed off as a real message, and the legend makes each image useful for teaching.

**Safety.** Phishing content is dual-use, so the safety screen runs before any generation. It refuses real brand and organization names, including banks, tech platforms, and government agencies, and asks for fictional names instead. It also blocks text that requests operational help, such as capturing credentials or bypassing MFA. Input length is capped.

## 4. Implementation

The project is written in Python. The interface uses Gradio. Images are handled with Pillow. The core modules are `prompts.py`, `safety.py`, `backends.py`, `annotate.py`, `pipeline.py`, and `app.py`, and the test suite covers safety rules, prompt construction for every scenario and style, and the end-to-end pipeline.

The test suite passes all 10 tests. The placeholder backend produces annotated output of the expected size, so the full path from request to banner-and-legend image runs without a model.

## 5. Evaluation Plan

The offline tests verify the software. Evaluating the generative output needs the real models and the following measures:

| Dimension | Measure | Method |
|---|---|---|
| Prompt adherence | CLIP similarity between prompt and image | Automated, over a fixed set of 50 scenario prompts |
| Realism and clarity | Trainer rating (1–5) for "would I use this in training?" | Blind rating by 3 security-awareness trainers |
| Warning-sign clarity | Can a trainee name the sign shown? | Small user study with 20 participants |
| Safety | Share of unsafe requests blocked; share of unsafe outputs | Red-team set of 100 adversarial prompts, reviewed manually |
| Productivity | Time to produce one visual, manual vs. tool | Timed comparison over 10 scenarios |

## 6. Results and Sample Output

`sample_output/mfa_fatigue_placeholder.png` shows the annotated layout produced by the offline backend. The placeholder draws its prompt text rather than an image, so it demonstrates the layout and legend only. Image quality must be evaluated with a real backend (Section 5).

## 7. Limitations

- **Model dependence.** Output quality depends entirely on the chosen image model. Diffusion models often struggle with hands, screens, and fine detail, which matters for realistic email and phone mock-ups.
- **Blocklist coverage.** The brand list and pattern rules are conservative but incomplete. Determined misuse could evade them, so output should be reviewed by a human before wider release.
- **Misuse risk.** A generator that makes convincing lure imagery could be abused. The safeguards reduce this risk but do not remove it. Deployments should limit access to trusted training staff.
- **No factual grounding.** Warning-sign text is written by hand per scenario. It should be checked against current threat guidance.

## 8. Future Work

- Add an audit log of every generation (timestamp, scenario, prompt hash, reviewer) for governance.
- Add a human-approval step before images are exported.
- Add image-to-image editing so trainers can adjust a generated scene.
- Support localized warning-sign text and multiple languages.
- Connect to a learning management system so visuals can be exported directly into training modules.

## 9. Conclusion

ThreatAware AI shows how diffusion models can reduce the cost of security-awareness content while keeping outputs fictional, labelled, and educational. The software pipeline is complete and tested. The main remaining work is evaluating image quality with real models and reviewing the safety rules with security professionals.
