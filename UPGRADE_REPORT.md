# Dependency Upgrade Report

**Generated:** 2025-11-25T10:07:58.040201  
**Total Upgrades:** 6

## Version Changes

| Package | Old Version | New Version | Change Type |
|---------|-------------|-------------|-------------|
| Flask | 2.0.1 | 3.1.2 | MAJOR |
| urllib3 | 1.26.5 | 2.5.0 | MAJOR |
| certifi | 2020.12.5 | 2025.11.12 | MAJOR |
| charset-normalizer | 2.0.0 | 3.4.4 | MAJOR |
| MarkupSafe | 2.0.1 | 3.0.3 | MAJOR |
| Werkzeug | 2.0.1 | 3.1.3 | MAJOR |

## Change Types Explained

- **MAJOR**: Breaking changes may be present (X.0.0)
- **MINOR**: New features, backward compatible (0.X.0)
- **PATCH**: Bug fixes, backward compatible (0.0.X)

## Next Steps

1. Review the changes above
2. Test your application with updated dependencies
3. Run test suite: `python test_dependencies.py`
4. If tests pass, replace `requirements.txt` with `requirements-updated.txt`
