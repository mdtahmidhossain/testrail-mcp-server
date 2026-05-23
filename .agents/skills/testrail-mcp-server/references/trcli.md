# TRCLI Bridge Reference

The bridge is intentionally conservative.

- `testrail_trcli_detect` checks whether TRCLI is available.
- `testrail_trcli_validate_report` parses XML/JSON shape without contacting TestRail.
- `testrail_trcli_preview_upload` and `testrail_trcli_build_upload_command` return redacted argv and do not execute.
- `testrail_trcli_upload_results` runs a fixed argv with `subprocess.run(..., shell=False)` only when mutation and upload gates pass.

Do not run report producers. Do not regenerate checked-in sample reports. Preserve parser-specific flags such as `parse_robot`, `--case-matcher name`, `-n`, and `--special-parser saucectl` when building commands.
