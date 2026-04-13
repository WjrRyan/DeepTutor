# DeepTutor x OpenMAIC Design

## Goal

Turn DeepTutor into a conversational lesson-planning surface that can package chat context, knowledge-base hints, and learner context into an OpenMAIC interactive classroom request.

## Product Shape

The merged experience lives inside the existing DeepTutor chat workspace. Users stay in one thread, ask for help planning a lesson, and trigger an OpenMAIC classroom from the assistant response. Before generation, DeepTutor shows a lightweight classroom intent confirmation step so the user can adjust the topic, goal, learner level, duration, style, and output scenes.

## MVP Scope

- Keep the existing `classrooms/openmaic` backend contract.
- Add a visible “classroom intent” confirmation flow in chat before creating the OpenMAIC job.
- Pre-fill the form from the current chat snapshot, latest assistant answer, selected knowledge bases, and language.
- Continue using the existing classroom cards for queued/running/completed states.
- Persist the existing result sync flow into chat history and notebook.

## User Flow

1. User asks DeepTutor for teaching help in normal chat.
2. Assistant responds.
3. User clicks the classroom action on that assistant response.
4. DeepTutor opens a classroom intent sheet/modal with suggested fields.
5. User confirms or edits the request.
6. DeepTutor creates the OpenMAIC job and shows progress in the classroom cards area.
7. When the result is synced back, the thread gains a classroom summary and launch link.

## Boundaries

- No new dashboard or teacher admin workspace in this iteration.
- No automatic classroom generation without user confirmation.
- No background agent policy for deciding when to create classrooms.
- No analytics or grading loop beyond what OpenMAIC already returns.

## Architecture

Frontend owns the new orchestration surface. It derives a `ClassroomIntentDraft` from `MessageRequestSnapshot` plus the paired assistant message, renders an editable confirmation UI, and submits the existing `createOpenMAICClassroom` API call.

Backend remains responsible for:

- turning the request into an OpenMAIC payload,
- persisting classroom jobs in SQLite,
- polling individual job state when requested,
- saving synced classroom results into notebook/chat/memory.

## Components

- `web/app/(workspace)/page.tsx`
  - Own classroom draft state and open/close/submit handlers.
- `web/components/chat/home/ChatMessages.tsx`
  - Keep the assistant message action that starts classroom generation, but route it into the new draft flow.
- `web/components/chat/home/ClassroomIntentDialog.tsx`
  - New focused UI for editing classroom intent before submission.
- `web/lib/classroom-intent.ts`
  - New helper for building a draft from chat context.

## Data Flow

Input sources:

- user prompt from `MessageRequestSnapshot.content`
- assistant explanation from the paired assistant message
- language from snapshot/session state
- knowledge-base selections from snapshot
- message ids from snapshot if available, otherwise backend fallback

Submission payload:

- `session_id`
- `source_message_ids`
- `topic`
- `goal`
- `language`
- `duration_minutes`
- `learner_level`
- `teaching_style`
- `kb_context`
- `memory_summary`
- `preferred_output_scenes`
- `assistant_message`

## Error Handling

- Validation stays on the client for required fields and duration bounds.
- API failures continue to surface in the existing classroom error banner.
- Closing the dialog should not clear existing classroom cards.

## Verification

- Typecheck and lint the frontend changes.
- Run targeted backend API tests to ensure the classroom contract still matches.
- Manually verify:
  - draft opens from assistant message action,
  - edits are reflected in submitted job,
  - job card appears,
  - refresh flow still works.
