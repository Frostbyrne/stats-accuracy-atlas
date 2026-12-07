# Prints e.g. "Distributions 0.25.x / SpecialFunctions 2.x"
using Distributions, SpecialFunctions
print("Distributions ", pkgversion(Distributions), " / SpecialFunctions ", pkgversion(SpecialFunctions))
