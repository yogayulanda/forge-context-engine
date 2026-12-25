---
id: specialty.mobile-react-native
title: "Specialty: Mobile React Native"
type: meta
status: confirmed
confidence: high
source: human
evidence: [{ type: doc, ref: ../../modes/orchestrate.md }]
owner: forge-context-engine
updated: 2026-12-25
applies_to: [executor, reviewer]
applies_when: the mobile change touches React Native code (`react-native` in `package.json`); use together with `mobile`
---

# Specialty: Mobile React Native

Overlay for `forge-orchestrate` workers. Each worker reads `Load` and only the `As <role>` section for its own role. It never changes the role's steps, gates, stop conditions, or limits.

To customize, copy this file to `.forge/agents/mobile-react-native.md` and edit the copy. A file in `.forge/agents/` with the same name wins, and `forge update` never overwrites it. The repo's existing React Native style wins over every rule here.

Sources, after the repo's own lint config and code: [Rules of React](https://react.dev/reference/rules), [React Native Security](https://reactnative.dev/docs/security), [Optimizing FlatList Configuration](https://reactnative.dev/docs/optimizing-flatlist-configuration), and [React Native Accessibility](https://reactnative.dev/docs/accessibility). Code must be easy to read for a developer new to the repo.

## Load
- `package.json` (React Native version, Expo or bare, navigation, state, and storage libraries), the lint and TypeScript config, and the nearest existing screen, hook, and test of the same kind.

## As executor
- Structure: follow the repo layout. New screens go in the existing screens or feature folder; a helper lives next to the feature that uses it; no new `utils/` or `helpers/` dump. Use `.ios.tsx`/`.android.tsx` files only when platform behavior really differs; `Platform.select` for small differences.
- Names: one exported component per file, file named like the component (`TransferScreen.tsx`); hooks start with `use`; handlers `handleSubmit`; booleans `isLoading`.
- Rules of React: pure render, hooks only at the top level, every effect dependency listed (never silence `react-hooks/exhaustive-deps`), effects only for things outside React, derived values computed during render.
- Lists: a long or unbounded list uses `FlatList`, `SectionList`, or the repo's list component, never `ScrollView` with `map`. Give a stable `keyExtractor`, define `renderItem` outside the JSX (with `useCallback`), wrap heavy items in `memo`, and add `getItemLayout` when rows have a fixed height.
- Performance: no heavy work on the JS thread during render, scroll, or animation; use the repo's animation library or the native driver; no `console.log` left in app code.
- Styles: `StyleSheet.create` or the repo's styling system with its theme tokens; no inline style objects inside list items.
- Secrets and storage: no API key or secret in the bundle, because anything shipped in the app can be read; `react-native-config` style values are for endpoints, not secrets. Tokens and credentials go only in Keychain/Keystore through the repo's wrapper (for example `react-native-keychain` or `expo-secure-store`). AsyncStorage holds only non-sensitive data; never persist sensitive form data or tokens in a stored state tree.
- Network and links: HTTPS only; keep certificate pinning when the repo has it; never put tokens or personal data in deep links; never send tokens or personal data to crash or monitoring tools.
- Accessibility: every touchable and icon button has `accessibilityLabel` and `accessibilityRole`; touch targets are at least 44x44 pt (iOS) and 48x48 dp (Android).
- Native changes: a new native module or permission must be in the SDD; implement both iOS and Android unless the SDD says one; add the iOS usage description string for every new permission.
- Tests: Jest with React Native Testing Library, querying by role, label, or text; test behavior, not internal state.
- Tools: run the repo's lint, type check, formatter, and Jest for the changed files; run the platform builds only when the ECP lists them.

## As reviewer
- Let the linter and formatter judge style; review what they cannot see.
- MAJOR: a token, secret, or personal data in the bundle, AsyncStorage, logs, crash reports, or a deep link; a plain `http://` call; a long list rendered with `ScrollView` and `map`; a Rules of Hooks violation or silenced `exhaustive-deps`; only one platform implemented when the SDD needs both; a new permission without a reason in the SDD or a usage string.
- MINOR: inline styles in list items, an anonymous `renderItem`, a missing `accessibilityLabel`, a touch target below the minimum, unclear names.
