# Instalação e manutenção

O Codex descobre `.agents/skills` no diretório de trabalho até a raiz do repositório e `~/.agents/skills` na conta do usuário. A descoberta pode mostrar caminhos duplicados. O mecanismo de distribuição por plugins é uma alternativa para compartilhar um pacote instalado via catálogo. Quando houver um plugin com as mesmas skills, escolha uma única origem antes de instalar. [Documentação oficial do Codex](https://developers.openai.com/codex/skills/)

## Projeto

No repositório MQDK, as skills descobertas já estão na origem canônica. Para instalar em um projeto existente, execute a partir do MQDK:

```powershell
python scripts/skills.py status --project 'C:\Meus Mods\Demo'
python scripts/skills.py install --project 'C:\Meus Mods\Demo' --dry-run
python scripts/skills.py install --project 'C:\Meus Mods\Demo'
```

Para versionar a instalação no projeto consumidor, o mantenedor pode registrar as pastas canônicas e `.agents/skills/.mqdk-installed.json` no próprio Git. Para uso individual, o escopo de usuário pode ser mais conveniente. O instalador verifica colisões nos caminhos de projeto ativos e no diretório de usuário. A descoberta do próprio Codex cobre plugins e outros caminhos cadastrados no host.

## Usuário

A partir de um mod que ainda não tem as skills do MQDK instaladas, use o caminho absoluto para `scripts/skills.py` e o escopo `--user`. A origem canônica do próprio MQDK também fica visível quando quem tem uma cópia de usuário abre o repositório do MQDK. Para validar o escopo de usuário, abra um mod sem cópia local.

## Atualizar e remover

Obtenha a revisão do MQDK desejada via Git e execute o instalador dessa revisão. Use o mesmo escopo que instalou.

```powershell
python scripts/skills.py update --project 'C:\Meus Mods\Demo'
python scripts/skills.py remove --project 'C:\Meus Mods\Demo'
```

O instalador registra propriedade e hashes das pastas, deixa as skills de terceiros em seus caminhos, e interrompe quando encontra homônimo ou divergência local. Revise e salve suas alterações locais antes de atualizar ou remover uma cópia modificada. Para um checkout que simplesmente registra o MQDK como skills de repositório, controle suas revisões com Git.

Abra um chat no projeto consumidor e confira as skills pelo seletor `$` ou pelo [verificador de descoberta](../evals/README.md). Reinicie o Codex se o seletor ainda estiver desatualizado.

## Preparar a distribuição pública

Em um checkout de desenvolvimento, rode `python scripts/public_bundle.py PASTA_NOVA`. O exportador inclui `VERSION`, as skills canônicas, os fixtures e os arquivos para verificá-los. Os JARs incluídos são apenas os Wrappers dos fixtures. Instale a partir da árvore preparada em um consumidor descartável no Windows e execute `status`, `update` e `remove`. Use o mesmo escopo previsto para o consumidor. A preparação é independente da publicação.

Prepare ferramentas opcionais depois da instalação, para a tarefa que as requer. Os pins e os comandos de preparo estão no [perfil de ferramentas externas](tools.md).
