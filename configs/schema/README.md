# Schema and validation

Profile schema v0.1 covers identity, geometry, routing, resource targets and research feature flags. A schema revision is independent of product generation. Derived reference LUT count must equal rows x columns x LUTs per tile; hard tile placement is not yet modeled. The starter validator performs explicit checks in Python. Reject unknown fields and invalid or duplicate IDs. A production generator must also enforce technology, topology and tool limits.
