---
id: specialty.frontend-react
title: "Specialty: Frontend React"
type: meta
status: confirmed
confidence: high
source: human
evidence: [{ type: doc, ref: ../../modes/orchestrate.md }]
owner: forge-context-engine
updated: 2026-12-25
applies_to: [executor, reviewer]
applies_when: the frontend change touches React code (`react` in `package.json`, `*.jsx`/`*.tsx` files in scope) and is not React Native; use together with `frontend`
---

# Specialty: Frontend React

Overlay for `forge-orchestrate` workers. Each worker reads `Load` and only the `As <role>` section for its own role. It never changes the role's steps, gates, stop conditions, or limits.

To customize, copy this file to `.forge/agents/frontend-react.md` and edit the copy. A file in `.forge/agents/` with the same name wins, and `forge update` never overwrites it. The repo's existing React style wins over every rule here.

Sources, after the repo's own lint config and code: [Rules of React](https://react.dev/reference/rules), [You Might Not Need an Effect](https://react.dev/learn/you-might-not-need-an-effect), [Choosing the State Structure](https://react.dev/learn/choosing-the-state-structure), and the [Testing Library guiding principles](https://testing-library.com/docs/guiding-principles). Code must be easy to read for a developer new to the repo.

## Load
- `package.json` (React version, state and data libraries, scripts), the lint and TypeScript config, and the nearest existing component, hook, and test of the same kind.

## As executor
- Structure: follow the repo layout. New feature code goes in its feature folder (`features/transfer/`); shared UI goes in the existing shared component folder. A helper lives next to the feature that uses it; no new `utils/` or `helpers/` dump.
- Files and names: one exported component per file, file named like the component (`TransferForm.tsx`); hooks start with `use` (`useTransferLimit.ts`); event props `onSubmit`, their handlers `handleSubmit`; booleans `isLoading`, `hasError`.
- Pure render: no side effects, fetches, or mutation of props, state, or hook return values during render. Never call a component as a function.
- Hooks: call them only at the top level of components and custom hooks, never in conditions or loops. List every dependency; never silence `react-hooks/exhaustive-deps`.
- Effects only sync with something outside React (subscription, timer, browser API, non-React widget) and clean up. Compute derived values during render, and handle user actions in event handlers, not in an effect.
- Data fetching goes through the repo's data layer (for example React Query or the existing API hooks), with loading, error, and cancel handled.
- State: keep the smallest state that works; no duplicated or derived state; keep it in the lowest component that needs it and lift it only when shared. Past two or three levels of prop passing, use the repo's context or state library.
- Lists use a stable ID as `key`, never the array index for items that can be added, removed, or reordered.
- Do not add `useMemo`, `useCallback`, or `memo` by default; add one only for a measured slowdown or to keep a value stable for a memoized child or an effect dependency.
- Types: when the repo uses TypeScript, type props and API data explicitly; no `any` without a comment saying why.
- Accessibility: use semantic elements (`button`, not a clickable `div`), a label for every input, and `alt` text for images.
- Security: never pass unsanitized data to `dangerouslySetInnerHTML`; never put a secret in client env variables, because bundler-exposed values (such as `VITE_*` or `NEXT_PUBLIC_*`) are public.
- Tests: Testing Library queries by role, label, or text, as a user would find the element; test behavior, not internal state; no snapshot-only tests.
- Tools: run the repo's lint (with the React Hooks rules), type check, formatter, and tests for the changed files.

## As reviewer
- Let the linter and formatter judge style; review what they cannot see.
- MAJOR: a Rules of Hooks violation or a silenced `exhaustive-deps`; side effects or mutation during render; an effect that only derives state or reacts to a user event; array index as `key` on a changing list; unsanitized `dangerouslySetInnerHTML`; a secret in client env or code.
- MINOR: unneeded memoization, unclear names, deep prop passing, a non-semantic clickable element, an input without a label, a test that queries by test ID or class when a role or label exists.
