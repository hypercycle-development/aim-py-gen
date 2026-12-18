"""Work out what a generated AIM actually needs to install.

Every project used to get the same fixed list - torch, torchaudio, transformers,
accelerate, protobuf - whatever the model was. An OLS regression came to about
12 GB because of it, most of that the CUDA wheels torch pulls on arm64.

A project now gets its own model package, the one thing the web wrapper needs,
and whatever the shims it actually uses need. Nothing else.
"""

# Third-party packages each shim module imports. Read off the imports in
# shims/*.py - keep this in step with them.
SHIM_REQUIREMENTS = {
    "audio": ["torch", "torchaudio", "scipy", "numpy"],
    # diffusers loads a Stable Diffusion pipeline, whose text encoder and
    # tokenizer are transformers classes that diffusers imports by name at load
    # time - so a missing transformers is a ModuleNotFoundError from inside
    # the pipeline loader rather than at import.
    "diffusers": ["torch", "diffusers", "transformers"],
    "file": [],
    # auto-gptq is unmaintained and only works against transformers 4.x, which
    # does require accelerate for the from_pretrained path this shim uses.
    "gptq": ["torch", "transformers", "accelerate", "auto-gptq"],
    "image": [],
    "OLS": ["statsmodels"],
    "pipeline": ["torch", "transformers"],
    "text": [],
    "transformers": ["torch", "transformers"],
}

# pyhypercycle_aim passes on_startup, which starlette removed in 1.0.
BASE_REQUIREMENTS = ["starlette<1.0"]


def requirements_for(model_name, shim_modules, extra=None):
    """The install list for one project, in a stable order and deduplicated.

    model_name is the project's own model package. shim_modules is the set of
    shim module names the project uses, as generate.py collects them. extra is
    the optional `extra_requirements` list from config.yml, for a model whose
    dependencies this cannot work out - it is the escape hatch, and anything
    needing it is worth a comment in the config.
    """
    ordered = []

    def add(package):
        if package and package not in ordered:
            ordered.append(package)

    add(model_name)
    for package in BASE_REQUIREMENTS:
        add(package)

    unknown = []
    for module in sorted(shim_modules):
        if module in SHIM_REQUIREMENTS:
            for package in SHIM_REQUIREMENTS[module]:
                add(package)
        else:
            unknown.append(module)

    for package in (extra or []):
        add(package)

    return ordered, unknown
