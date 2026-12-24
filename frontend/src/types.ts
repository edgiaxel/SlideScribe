export type ViewMode = 'home' | 'editor' | 'import' | 'study';

export interface Citation {
  id: string;
  type: 'slide' | 'audio';
  source_title: string;
  reference_label: string;
  details?: string;
}

export interface QuizOption {
  id: string;
  text: string;
  correct: boolean;
}

export interface QuizQuestion {
  id: number;
  topic: string;
  question: string;
  options: QuizOption[];
  explanation: string;
  source_ref?: string;
}

export interface Flashcard {
  id: number;
  term: string;
  definition: string;
  source_ref?: string;
}

export interface StudySet {
  note_id: string;
  note_title: string;
  quiz_questions: QuizQuestion[];
  flashcards: Flashcard[];
}

export interface SlidePage {
  page_number: number;
  text: string;
  char_count: number;
}

export interface TranscriptSegment {
  id: number;
  start_time: number;
  end_time: number;
  timestamp_label: string;
  text: string;
}

export interface SourceMaterial {
  id: string;
  filename: string;
  file_type: 'pdf' | 'audio';
  file_size_bytes: number;
  slide_pages?: SlidePage[];
  transcript_segments?: TranscriptSegment[];
  total_slides?: number;
  duration_seconds?: number;
}

export interface ProcessingJob {
  job_id: string;
  note_id?: string;
  workspace: string;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  current_stage: string;
  stages_completed: string[];
  error_message?: string;
  sources: SourceMaterial[];
  created_at: string;
  updated_at: string;
}

export interface Note {
  id: string;
  title: string;
  content: string;
  workspace: string;
  citations: Citation[];
  word_count?: number;
  created_at?: string;
  updated_at?: string;
}

export interface NoteItem {
  id: string;
  title: string;
  course: string;
  updatedAt: string;
  wordCount: number;
  preview: string;
  sourceCount: number;
}

export interface WorkspaceFolder {
  id: string;
  name: string;
  notes: { id: string; title: string }[];
}

export const INITIAL_DEFAULT_NOTE: Note = {
  id: 'sample-note',
  title: 'Sample note',
  workspace: 'Examples',
  content: '<h2>Sample note</h2><p>This demonstration content is for the editor preview. It is not from an uploaded lecture.</p>',
  citations: []
};

export const SAMPLE_WORKSPACES: WorkspaceFolder[] = [
  {
    id: 'examples',
    name: 'Examples',
    notes: [{ id: 'sample-note', title: 'Sample note' }]
  }
];
