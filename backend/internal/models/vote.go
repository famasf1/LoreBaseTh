package models

import "time"

// Vote represents a community vote on content
type Vote struct {
	VoteID    string    `json:"voteId" db:"vote_id"`
	ContentID string    `json:"contentId" db:"content_id"`
	UserID    *string   `json:"userId" db:"user_id"`
	VoteType  string    `json:"voteType" db:"vote_type"` // up, down
	IPAddress string    `json:"-" db:"ip_address"`
	CreatedAt time.Time `json:"createdAt" db:"created_at"`
}