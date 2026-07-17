# File Tree

`ai-context-builder/`

├── docs/
│   ├── configuration.md  (3.5 KB)
│   ├── installation.md  (1.5 KB)
│   └── usage.md  (3.5 KB)
├── output/
│   └── ai-context-builder/
├── src/
│   ├── ai_context_builder/
│   │   ├── application/
│   │   │   ├── detectors/
│   │   │   │   ├── __init__.py  (76 B)
│   │   │   │   ├── dependency_parser.py  (11.8 KB)
│   │   │   │   ├── doc_detector.py  (3.5 KB)
│   │   │   │   ├── framework_detector.py  (11.5 KB)
│   │   │   │   ├── language_detector.py  (4.2 KB)
│   │   │   │   └── package_manager_detector.py  (3.9 KB)
│   │   │   ├── generators/
│   │   │   │   ├── __init__.py  (61 B)
│   │   │   │   ├── company_index_generator.py  (4.3 KB)
│   │   │   │   ├── context_generator.py  (7.6 KB)
│   │   │   │   ├── dependencies_generator.py  (1.8 KB)
│   │   │   │   ├── file_tree_generator.py  (2.2 KB)
│   │   │   │   ├── important_files_generator.py  (3.8 KB)
│   │   │   │   ├── manifest_generator.py  (3.8 KB)
│   │   │   │   ├── summary_generator.py  (5.2 KB)
│   │   │   │   └── tech_stack_generator.py  (2.4 KB)
│   │   │   ├── __init__.py  (76 B)
│   │   │   ├── orchestrator.py  (10.5 KB)
│   │   │   └── scanner.py  (4.8 KB)
│   │   ├── config/
│   │   │   ├── __init__.py  (42 B)
│   │   │   └── settings.py  (7.1 KB)
│   │   ├── domain/
│   │   │   ├── __init__.py  (62 B)
│   │   │   ├── entities.py  (6.5 KB)
│   │   │   └── interfaces.py  (1.8 KB)
│   │   ├── infrastructure/
│   │   │   ├── __init__.py  (71 B)
│   │   │   ├── archiver.py  (1.4 KB)
│   │   │   ├── filesystem.py  (7.6 KB)
│   │   │   └── git_reader.py  (6.1 KB)
│   │   ├── __init__.py  (136 B)
│   │   └── cli.py  (11.0 KB)
│   └── ai_context_builder.egg-info/
│       ├── dependency_links.txt  (1 B)
│       ├── entry_points.txt  (67 B)
│       ├── PKG-INFO  (4.0 KB)
│       ├── requires.txt  (180 B)
│       ├── SOURCES.txt  (2.0 KB)
│       └── top_level.txt  (19 B)
├── templates/
├── tests/
│   ├── fixtures/
│   │   ├── sample_go_project/
│   │   ├── sample_node_project/
│   │   └── sample_python_project/
│   ├── __init__.py  (0 B)
│   ├── conftest.py  (5.2 KB)
│   ├── test_detectors.py  (12.2 KB)
│   ├── test_filesystem.py  (5.7 KB)
│   ├── test_generators.py  (9.8 KB)
│   └── test_scanner.py  (3.4 KB)
├── ai_context_builder.log  (530 B)
├── ai_context_config.yaml  (1.1 KB)
├── Makefile  (1.7 KB)
├── PROJECT_SPEC.md  (2.5 KB)
├── pyproject.toml  (1.6 KB)
├── README.md  (2.9 KB)
└── TASKS.md  (2.0 KB)