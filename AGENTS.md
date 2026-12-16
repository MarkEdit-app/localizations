# Translating MarkEdit

MarkEdit is a Markdown editor for macOS. Write for someone who uses it every day. They should be able to predict what a command will do, recognize the same feature across screens, and understand an alert without consulting the English UI.

Read the [translation contract](README.md#translation-contract) first. In [reference.json](reference.json), read `comments` for each label, menu command and relevant parent menu. Ignore `ids` when translating. [French](translations/fr.json) illustrates the file structure, not the vocabulary or grammar to imitate.

## Choose the scope

- **New language:** For “Add German localization”, create `translations/de.json`. Use the requested script or region when specified. Work through both reference sections in order. Aim to translate every entry, including accessibility text and error messages. Do not copy a different language file and leave its values in place.
- **Reference update:** Compare the old and new reference. Check changed comments even when the English key is unchanged. Translate additions, migrate renamed paths, and remove obsolete keys. An ID-only change under an unchanged menu path needs no translation edit.
- **User report:** Locate the exact control using the reported wording and UI location. Check all uses of a shared key before changing it. Fix the reported problem without rewriting unrelated translations.

Edit only the requested language files. Do not regenerate the reference, change the validator, or add keys to work around a translation problem.

## Translate in context

1. **Settle terminology first.** Check the target language's macOS menus or Apple's localized Mac User Guide for standard actions. Keep a short working glossary for recurring terms such as headings, bookmarks, selection, extensions and versions. Respect existing choices unless they are misleading.
2. **Translate the action, not the English words.** A menu command, toggle, status and warning may need different grammar. `Format > List` means bullets; the toolbar's `Toggle List` covers several list styles. `File > Bookmarks` concerns access to files and folders, not positions in a document.
3. **Write natural interface copy.** Follow local conventions for capitalization, punctuation, spacing, quotation marks and formality. Preserve product names, shortcuts, file extensions and technical notation. Use complete phrases for Quick Search. Keep destructive actions explicit about what will be lost.
4. **Fit the control.** Don't impose an English character limit. In French, `Police système à chasse fixe` was cut off when the picker appended ` - 15.0` in a monospaced font. `Système mono` fit. Prefer familiar short wording over obscure abbreviations.

If the context is unclear, check the corresponding action in [MarkEdit](https://github.com/MarkEdit-app/MarkEdit) when available. If a shared key genuinely cannot express both meanings, flag it with both contexts. Prefer a missing translation and built-in fallback to a misleading guess. Never pad coverage with English; unchanged names and established terms are fine.

## Review before handing off

- **Read the translation on its own** in a second pass. Group related commands and settings. Look for literal phrasing, inconsistent terms, indistinguishable sibling commands and reversed meanings such as enable/disable or keep/delete.
- **Check against the source.** Review untranslated values and missing keys. Try [runtime values](README.md#values-inserted-at-runtime) in the sentences: `2 of 5`, one versus several versions, a long filename, or an error with a line and column. Check that arguments still mean the right things after reordering.
- **Run the [local checks](README.md#local-checks)** for each changed language and build a temporary pack. Compare the reported coverage with the reference; a passing validator allows partial translations. Review the diff, including any new files.
- **Check the [interface](README.md#reviewing-the-interface)** when possible. Don't replace someone's installed pack without permission. If you can't run MarkEdit, identify the highest-risk controls for a manual check rather than claiming they fit.

Report coverage, checks performed, and any specific uncertainties or untested screens. For a wording question, include the exact English key or menu path so a native speaker can review it without reading the whole file.
