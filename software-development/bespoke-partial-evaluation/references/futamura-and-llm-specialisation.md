# Futamura, and why an LLM counts as a specialiser

Companion to `../SKILL.md`. This is the theory we actually use, stripped of what we do not need.

## The shape of the thing

A **partial evaluator** `mix` takes a two-argument program `p` and a value `a` for the argument
that will not change, and returns a *residual* program `p_a` that takes only `b`:

```
mix(p, a) = p_a        where  p(a, b) = p_a(b)
```

The residual is **specialised**: the constant is gone from the code, not merely passed in. Meijer's
demo: `f(n)` specialised at `n = 5` yields a program with `5` unfolded into it, so there is no
`n` any more. Extrapolated to React: specialise with respect to the framework and the residual has
no framework dependency — you reimplemented only the 10% of it you called.

Equivalence is the hard part, and it is why this skill demands an oracle before anything else.
`mix` is only correct if `p_a(b) = p(a, b)` for every `b` in the domain. For a scheduler or a
report generator, "every `b`" means the input space we actually see — which is what a fixture set
buys you.

## The three Futamura projections

| Projection | Feeding `mix` | Result | Engineering reading |
|---|---|---|---|
| First | an interpreter + a program | the program compiled | A generic engine is only needed because we did not know the workload at build time. We do. |
| Second | `mix` + an interpreter | a compiler | You can build the specialiser once and point it at many interpreters. |
| Third | `mix` + `mix` | a compiler generator | Generating specialisers automatically. This is the pinnacle, and it is not what we are attempting. |

Real-world use is not exotic: `GraalVM`/`Truffle` build JIT compilers by partial evaluation in
production. That is the existence proof that the mechanism works; it is also the reminder that the
Oracle Labs version took very serious people real years.

## Why the LLM is already the specialiser

An LLM is an interpreter: system prompt = program, user message = dynamic input, output = result.
It is also a partial evaluator: give it a function plus a value and ask it to specialise, and it
unfolds, substitutes and returns a residual. So the step that took the textbook authors a decade
is a prompt, with a model-quality caveat: the residual must be *tested*, because a model will
happily produce a program that looks specialised and computes something else.

Meijer's extension — a model specialising another model (partially evaluate MNIST down to digits
0–4 by rewriting weights and architecture) — is the interesting part and is exactly where caution
belongs: "the model rewrote its own weights" is indistinguishable, from the outside, from "the
model produced a different model", unless you have held-out evaluation. Treat model-level
specialisation as unproven for our purposes; treat code-level specialisation as proven and useful.

## Residualisation checklist

Before you call something specialised, all five must hold:

1. The static parameter is named and **appears nowhere** in the residual as a variable or config
   read — it is either inlined as a literal or eliminated by a generated branch.
2. The residual's dependency list is shorter than the original's, and every remaining dependency is
   one you can justify in a sentence.
3. The oracle (step 3 of the skill) passes on inputs the specialiser never saw while specialising.
4. The residual has fewer failure modes, not just fewer lines — count them and say which.
5. Deleting the original is one commit, and it happened.

## Failure modes of the method itself

- **Over-specialisation**: baking in a value that later varies. Symptom: a change that used to be
  config now requires a code change and a redeploy. Bound it — specialise only what is truly static
  for the life of the artefact, and write the review date next to it.
- **Oracle drift**: the golden was captured from a system that was already wrong. Freeze the golden
  from a run you have inspected, and record its date.
- **Trusting the residual's prose**: for generated text, structure and quote-verification are the
  only cheap checks. Never accept "it reads well" as equivalence.
