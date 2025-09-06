package models

import "time"

// Game represents a supported game in the platform
type Game struct {
	GameID      string    `json:"gameId" db:"game_id"`
	Name        string    `json:"name" db:"name"`
	NameThai    string    `json:"nameThai" db:"name_thai"`
	Description string    `json:"description" db:"description"`
	IconURL     string    `json:"iconUrl" db:"icon_url"`
	IsActive    bool      `json:"isActive" db:"is_active"`
	CreatedAt   time.Time `json:"createdAt" db:"created_at"`
}