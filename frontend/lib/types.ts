export type Project = {
  id: number;
  title: string;
  domain: string;
  problem_statement: string;
  objective: string;
  keywords: string;
  created_at: string;
  paper_count: number;
};

export type Paper = {
  id: number;
  project_id: number;
  filename: string;
  status: string;
  page_count: number;
  uploaded_at: string;
};

export type Analysis = {
  paper_id: number;
  filename: string;
  title: string;
  abstract: string;
  methodology: string;
  dataset: string;
  result: string;
  limitation: string;
  future_scope: string;

  gap_matrix: string;
  improvement: string;

  relevance_score: number;
  relevance_reason: string;

  novelty_score: number;
  novelty_reason: string;
};

export type ComparisonRow = {
  paper_id: number;
  paper_name: string;
  relevance_score: number;
  gap_matrix: string;
  improvement: string;
};