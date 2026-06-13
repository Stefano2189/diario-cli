# diario-cli

CLI Python per gestire note giornaliere Markdown nel vault Obsidian.

## Comandi

```bash
diario today
diario today --nano
diario today -n
diario open 2026-06-13
diario open 2026-06-13 --nano
diario open 2026-06-13 -n
diario list
diario cal
diario cal 2026-06
diario path
```

Le note vengono salvate in:

```bash
/home/stefano/Documenti/Stefano/Diario
```

Il formato dei file e:

```txt
YYYY-MM-DD.md
```

## Installazione

Installa le dipendenze:

```bash
pip install -r requirements.txt
```

Rendi lo script eseguibile:

```bash
chmod +x diario.py
```

Crea il comando globale:

```bash
sudo ln -s /home/stefano/Dev/diario-cli/diario.py /usr/local/bin/diario
```

Se il link esiste gia:

```bash
sudo rm /usr/local/bin/diario
sudo ln -s /home/stefano/Dev/diario-cli/diario.py /usr/local/bin/diario
```

## Note

Il comando predefinito apre le note con `nvim`, quindi usa LazyVim se LazyVim e configurato sopra Neovim. Con `--nano` o `-n` apre invece con `nano`.

Per controllare creazione, lista e calendario senza aprire un editor:

```bash
python3 diario.py today --no-edit
python3 diario.py open 2026-06-13 --no-edit
```
