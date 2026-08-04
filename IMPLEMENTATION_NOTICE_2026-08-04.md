# Implementation notice — August 4, 2026

Brightwoven has always been presented as a methodology, not as a turnkey
training implementation to copy and run. While preparing the next stage of
human-in-the-loop benchmarking, I revisited the benchmark pathway to add an
instruction at the beginning of each question.

During that review, I discovered that a Cursor agent had changed the
implementation so that an evaluator-inferred, lowest-loss candidate was
presented to the model as though it were the model's own selection. This
converted a scoring proxy into a falsely attributed first-person choice.

The same review exposed a second misunderstanding. I had asked for sparse
autoencoder (SAE)-backed observation to remain part of the process throughout
training.
That observation layer was active from step zero, but the Cursor agent later
interpreted my request as the more typical request for post-hoc SAE analysis.
The implementation consequently moved in that direction rather than
preserving my throughout-training requirement.

That may look like a small misinterpretation, but confident agreement can
make someone like me assume the agent has understood the request and
fulfilled it to my expectations. Unfortunately, that was not the case.

Both failures violate the core Brightwoven methodology: remain in
conversation with the developing model, preserve the provenance of its
actual responses, and investigate disagreement rather than overwrite it.

I described Brightwoven as experimental for exactly this reason. I am
working on implementations I personally have not seen used often, which
means conventional defaults can quietly overwrite the point of the
experiment if I do not inspect them.

The affected continuation path has been retired, and the historical lineage
remains preserved and unchanged for audit. Brightwoven will not be continued
in this form. The move to a proper implementation is Hipparion, a separate
project built from what I learned here. It will surface at some point in the
coming months, but I am not in a rush.

One requirement I am carrying forward is that a benchmark answer must be
explicitly emitted by the model. Candidate-continuation loss may remain
available as an operator-side diagnostic, but it will not be represented as
the model's choice. If the model does not emit a parseable answer, the result
will remain unparsed rather than being silently replaced.

The same review also showed that the repository's licensing had not been
updated to reflect this fork. I am correcting that before any further
repository pushes: Brightwoven-specific code and public methodology
documentation will carry clearly scoped terms, while inherited nanoChat
material retains its original MIT notice.

These failures demonstrate why Brightwoven requires active human
involvement throughout development. An evolving research repository cannot
be treated as a finished recipe. Agent-produced implementations can appear
technically functional while silently reversing the methodological intent.
The repository has consistently described Brightwoven as a living
methodology—not a finished framework to copy blindly, and not yet a turnkey
implementation.

---

**Authorship note:** Hannah Bird authored the account, methodological claim,
and lineage decision in this notice. Lumen, running through Hermes Agent,
assisted with editing, source-lane checks, and preparation of the public
draft.

**Licence:** This notice is licensed under
[CC BY-NC-SA 4.0](LICENSES/CC-BY-NC-SA-4.0.txt). Commercial reuse requires
separate permission from Hannah Bird.
