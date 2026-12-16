# Usage

!!! warning "Coming soon"
    Full usage documentation is coming soon.

---

## Preview

Once installed, each PDK is imported as a subpackage of `cornerstone_forge` and used as a PhotonForge technology and component provider:

```python
import photonforge as pf
from cornerstone_forge import SOI220P as pdk

# Register the technology
tech = pdk.soi220p_pdk()
pf.config.default_technology = tech

# Use a component from the catalogue
mmi = pdk.component("SOI220_1550nm_TE_strip_1x2_MMI")
print(list(mmi.ports.keys()))   # ['P1', 'P2', 'P3']
```

For the full component catalogue and technology API, see the [PDK reference](../pdks/SOI220P.ipynb).
