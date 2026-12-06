# Contribuição | Contributing

## Português

MVP acadêmico e experimental em Django. Não representa oficialmente a organização estudada nem se conecta aos seus sistemas.

Use [Issues](https://github.com/RMBarros-Dev/Olokuti-Digital/issues) para dúvidas técnicas, problemas comuns e sugestões. Para propor uma solução, abra um pull request pequeno e informe o objetivo, arquivos afetados, verificações e limitações conhecidas. Para segurança ou conduta, use os canais privados da [política de segurança](SECURITY.md) ou do [código de conduta](CODE_OF_CONDUCT.md).

Use Python 3.12 em um ambiente virtual e siga o [guia local](README.pt-BR.md#07--começar-localmente). Para rodar a aplicação, configure uma base PostgreSQL local, copie `.env.example` para `.env` e substitua os valores de exemplo. Instale `requirements/development.txt`; os testes usam a configuração isolada `config.settings.test`.

Da raiz do repositório, execute:

```sh
python -m ruff check .
python manage.py check --settings=config.settings.test
python manage.py makemigrations --check --dry-run --settings=config.settings.test
python -m pytest -q
```

Cubra mudanças de comportamento, permissões e autenticação com testes focados. Quando aplicável, confira migrações, catálogos gettext `.po` e arquivos compilados `.mo`. Use dados sintéticos; `seed_demo` é exclusivo de ambiente de desenvolvimento com `DEBUG=True`. Não inclua credenciais, bases locais ou dados reais.

O código e a documentação originais seguem a [licença MIT](LICENSE); contribuições seguem os termos do repositório, sem licenciar marcas, dados ou materiais de terceiros.

## English

An academic, experimental Django MVP, not an official system or integration with the organization it studies.

Use [Issues](https://github.com/RMBarros-Dev/Olokuti-Digital/issues) for technical questions, ordinary bugs and suggestions. Use a focused pull request to describe intent, affected files, checks and known limitations. Report security or conduct concerns privately through the [security policy](SECURITY.md) or [code of conduct](CODE_OF_CONDUCT.md).

Use Python 3.12 in a virtual environment and follow the [local setup guide](README.md#08--local-installation). To run the application, configure a local PostgreSQL database, copy `.env.example` to `.env`, and replace the sample values. Install `requirements/development.txt`; tests use the isolated `config.settings.test` settings.

From the repository root:

```sh
python -m ruff check .
python manage.py check --settings=config.settings.test
python manage.py makemigrations --check --dry-run --settings=config.settings.test
python -m pytest -q
```

Add focused tests for behavior, permission and authentication changes. Check migrations and gettext `.po` source and `.mo` compiled catalogs when relevant. Use synthetic data only; `seed_demo` is development-only and requires `DEBUG=True`. Do not include credentials, local databases or real records.

Original code and documentation follow the [MIT License](LICENSE); contributions follow those terms and do not license third-party marks, data or materials.
