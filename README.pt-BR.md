<div align="center">
  <img src="assets/logo.svg" alt="LayerFetch" width="480"/>

  **Seu wallpaper. Seu terminal. Em sintonia.**

  ![Windows](https://img.shields.io/badge/plataforma-Windows-0078D6)
  ![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB)
  ![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-72e2d1)

  [English](README.md) · **Português brasileiro**
</div>

---

> [!IMPORTANT]
> **O Layer é obrigatório.** O LayerFetch é um complemento do aplicativo
> independente **Layer**. Não inclui o Layer e não oferece suporte alternativo
> ao wallpaper padrão do Windows. O Layer deve fornecer
> `%LOCALAPPDATA%\WiredWalls\current.bmp`.

## Recursos

- Detecção de mudanças de wallpaper do Layer em tempo quase real.
- Reconhecimento de rostos humanos pelo **YuNet / OpenCV**.
- Detecção de rostos de anime com o classificador LBP.
- Recorte de imagem PNG de **384 × 384**, com resolução configurável.
- Recorte aleatório de detalhes quando nenhum rosto é encontrado.
- Extração de uma paleta dinâmica usando agrupamento de seis cores.
- Cores de WezTerm e Fastfetch sincronizadas com o wallpaper.
- Painel superior independente, sem perder histórico ou comandos digitados.
- Compatibilidade com **PowerShell** e **CMD**.
- Download das dependências oficiais com checagem de integridade.
- Sem Microsoft Store e sem Winget.

## Requisitos

Windows 10/11 x64, Layer aberto com wallpaper definido, conexão com a
internet e PowerShell. Python 3.11+ é recomendado; se não estiver instalado,
o instalador tenta baixar a versão 3.12 assinada pelo fornecedor.

## Instalação

Baixe este repositório como ZIP ou clone. Abra o PowerShell na pasta do projeto:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\install.ps1
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "$env:LOCALAPPDATA\LayerFetch\launch.ps1"
```

Use os atalhos **LayerFetch - PowerShell** e **LayerFetch - CMD** na área de trabalho. Mantenha a pasta do projeto no local de instalação. Cada atalho inicia uma nova janela com o painel ativo.

O instalador cria uma pasta separada em `%LOCALAPPDATA%\LayerFetch`.
Ele **não altera** a instalação existente do Layer ou do WallFetch.

## Personalização

Edite `%LOCALAPPDATA%\LayerFetch\config.json`. O exemplo completo fica em
[config/settings.example.json](config/settings.example.json).

| Parâmetro | Padrão | Função |
| --- | --- | --- |
| `portrait_size` | `384` | Tamanho do PNG |
| `detector_max_side` | `1024` | Resolução máxima para detecção |
| `face_threshold` | `0.72` | Confiança do detector humano |
| `face_padding` | `1.19` | Margem ao redor do rosto |
| `interval_seconds` | `0.6` | Intervalo de atualização |
| `random_patches` | `6` | Número de recortes alternativos |
| `accent_brightness` | `240` | Brilho da cor de destaque |
| `shell` | `powershell` | `powershell` ou `cmd` |

## Funcionamento

O programa acompanha o arquivo `current.bmp` do Layer, identifica
rostos humanos ou de anime, escolhe um detalhe de fallback quando necessário,
extrai cores do wallpaper e gera arquivos de configuração para WezTerm
e Fastfetch. A imagem é renderizada como **PNG real pelo WezTerm**,
não como arte ASCII pixelada. O terminal interativo permanece aberto no
painel inferior durante as atualizações.

## Problemas comuns

- **Layer obrigatório**: inicie o Layer e escolha um wallpaper.
- **Imagem não muda**: confira se `current.bmp` está sendo atualizado.
- **Download recusado**: o hash SHA-256 não bateu; não ignore a verificação.
- **Abrir CMD**: altere `shell` para `cmd` e reinicie o WezTerm.
- **Painel não aparece**: execute `python -m src.main --once` com o Python
  do ambiente `%LOCALAPPDATA%\LayerFetch\.venv` para ver o erro.

## Desinstalação

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\uninstall.ps1
```

A opção `-KeepConfig` preserva suas preferências. O Layer e o WallFetch
**não são apagados**.

## Privacidade, testes e licença

Nenhum wallpaper, cache ou binário pessoal é enviado ao GitHub.
Os modelos são baixados separadamente com verificação de integridade.
Os testes unitários rodam pelo GitHub Actions. Capturas reais e GIF serão
adicionados após validação visual sem dados pessoais.

O código do LayerFetch usa licença **MIT**.
Leia [LICENSE](LICENSE) e [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
para os créditos e as licenças do Fastfetch, WezTerm, OpenCV, NumPy,
YuNet e do detector de anime. O Layer continua independente.
