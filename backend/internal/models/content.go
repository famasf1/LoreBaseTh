package models

import "time"

// Content represents game guide content in the system
type Content struct {
	ContentID string    `json:"contentId" db:"content_id"`
	GameID    string    `json:"gameId" db:"game_id"`
	Title     string    `json:"title" db:"title"`
	Body      string    `json:"body" db:"body"`
	Images    []string  `json:"images" db:"images"`
	Tags      []string  `json:"tags" db:"tags"`
	Status    string    `json:"status" db:"status"` // draft, pending, approved, flagged
	Source    string    `json:"source" db:"source"` // ai, user, scraper
	AuthorID  *string   `json:"authorId" db:"author_id"`
	CreatedAt time.Time `json:"createdAt" db:"created_at"`
	UpdatedAt time.Time `json:"updatedAt" db:"updated_at"`
	VoteScore int       `json:"voteScore" db:"vote_score"`
	UpVotes   int       `json:"upVotes" db:"up_votes"`
	DownVotes int       `json:"downVotes" db:"down_votes"`
}