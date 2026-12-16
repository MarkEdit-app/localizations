# Translating MarkEdit

MarkEdit is a Markdown editor for macOS. Write for someone who uses it every day. They should be able to predict what a command will do, recognize the same feature across screens, and understand an alert without consulting the English UI.

Read the [translation contract](README.md#translation-contract) first. In [reference.json](reference.json), read `comments` for each label, menu command and relevant parent menu. Ignore `ids` when translating. [French](translations/fr.json) illustrates the file structure, not the vocabulary or grammar to imitate.

## Choose the scope

- **New language:** For “Add German localization”, create `translations/de.json`. Use the requested script or region when specified. Work through both reference sections in order. Aim to translate every entry, including accessibility text and error messages. Do not copy a different language file and leave its values in place.
- **Reference update:** Compare the old and new reference. Check changed comments even when the English key is unchanged. Translate additions, migrate renamed paths, and remove obsolete keys. An ID-only change under an unchanged menu path needs no translation edit.
- **User report:** Locate the exact control using the reported wording and UI location. Check all uses of a shared key before changing it. Fix the reported problem without rewriting unrelated translations.

Edit only the requested language files. Do not regenerate the reference, change the validator, or add keys to work around a translation problem.

## Terminology and menus

**Prefer Apple's first-party macOS wording.** Match the action, control type, language and region, not just the English word. For standard menu items, use the title people already see on their Mac.

| MarkEdit context | Where to check first |
| --- | --- |
| Standard File, Edit and Window commands | TextEdit menus |
| Find and Replace | Pages on Mac |
| File and folder operations | Finder |
| Settings, toggles and descriptions | System Settings |
| Scripting and automation | Script Editor |
| Markdown formatting | MarkEdit's reference comments and actual editor behavior |

Use the [macOS localization glossary](https://applelocalization.com/macos) or Apple's localized Mac User Guide to check unfamiliar terms. If results differ, prefer the equivalent command in an Apple Mac app over an iOS label or a literal translation. If Xcode includes a style guide for the target language, consult it for language-specific conventions. Some installations provide these under `~/Library/Developer/Xcode/CodingAssistant/codex/skills/__xcode/translation/references/`. Xcode is optional.

**Keep terminology consistent across the interface.** Start with a short working glossary of recurring concepts. For example, compare `File > Bookmarks`, `Add Bookmarks` and `Revoke Bookmark` with their uses in Quick Search, settings and alerts. Don't alternate synonyms for variety.

## Translate in context

1. **Identify the grammatical role.** In French, the `Update` button says `Mettre à jour` (verb), the `Updates` sidebar category says `Mises à jour` (noun), and the `Updating…` status says `Mise à jour…`. Consistency doesn't require identical wording.
2. **Match the control's purpose.** `Format > List` means bullets; the toolbar's `Toggle List` covers several list styles. `File > Bookmarks` concerns access to files and folders, not positions in a document. Keep destructive actions explicit about what will be lost.
3. **Use native typography.** Follow the target language's capitalization for each control rather than copying English title case. Use its typographic quotation marks, apostrophes and spacing, including nonbreaking spaces where appropriate. Preserve `…` rather than typing `...`. Keep product names, shortcuts, file extensions and technical notation intact.
4. **Fit the control without losing meaning.** In French, `Police système à chasse fixe` was cut off when the picker appended ` - 15.0` in a monospaced font. `Système mono` fit. If no natural shorter wording works, keep the accurate translation and flag the layout issue with the exact key, control and a screenshot when available.

If the context is unclear, check the corresponding action in [MarkEdit](https://github.com/MarkEdit-app/MarkEdit) when available. If a shared key genuinely cannot express both meanings, flag it with both contexts. Prefer a missing translation and built-in fallback to a misleading guess. Never pad coverage with English; unchanged names and established terms are fine.

## Review before handing off

- **Review menus one submenu at a time.** Check standard titles against Apple's wording, preserve ellipses, and read paired actions together. Flag duplicate sibling titles and distinguish changes to font size (`Bigger`), view magnification (`Zoom In`) and window size (`Window > Zoom`).
- **Read the translation on its own** in a second pass. Look for literal phrasing, inconsistent terms and reversed meanings such as enable/disable or keep/delete.
- **Check against the source.** Review untranslated values and missing keys. Try [runtime values](README.md#values-inserted-at-runtime) in the sentences: `2 of 5`, one versus several versions, a long filename, or an error with a line and column. Check that arguments still mean the right things after reordering.
- **Run the [local checks](README.md#local-checks)** for each changed language and build a temporary pack. Compare the reported coverage with the reference; a passing validator allows partial translations. Review the diff, including any new files.
- **Check the [interface](README.md#reviewing-the-interface)** when possible. Don't replace someone's installed pack without permission. If you can't run MarkEdit, identify the highest-risk controls for a manual check rather than claiming they fit.

Report coverage, checks performed, and any specific uncertainties or untested screens. For a wording question, include the exact English key or menu path so a native speaker can review it without reading the whole file.
