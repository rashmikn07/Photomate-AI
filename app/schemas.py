"""Pydantic request and response schemas for PhotoMate AI."""

from __future__ import annotations

from typing import Any, Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: str = Field(..., min_length=1)
    message: str = Field(..., min_length=1)
    image_id: Optional[str] = None
    mode: str = "companion"  # companion | creative_director | lighting_doctor | caption_creator
    camera_gear: Optional[str] = None


class NewSessionRequest(BaseModel):
    title: str = "New Studio Session"


class FilterApplyRequest(BaseModel):
    image_id: str
    filter_name: str = "natural_look"
    intensity: float = Field(default=1.0, ge=0.0, le=1.5)
    exposure: float = Field(default=0.0, ge=-50.0, le=50.0)
    contrast: float = Field(default=0.0, ge=-50.0, le=50.0)
    warmth: float = Field(default=0.0, ge=-50.0, le=50.0)
    vignette: float = Field(default=0.0, ge=0.0, le=1.0)
    fade: float = Field(default=0.0, ge=0.0, le=1.0)
    session_id: Optional[str] = None


class PoseMatchRequest(BaseModel):
    gender: str = "all"
    style: str = "all"
    location: str = "all"
    occasion: str = "all"
    posture: str = "all"
    query: str = ""


class StylistRequest(BaseModel):
    category: str = "traditional"  # traditional | western | college | festival
    occasion: str = "golden hour portrait"
    background: str = "garden"
    skin_undertone: str = "neutral"
    mood: str = "dreamy"
    notes: str = ""


class IdeaRequest(BaseModel):
    mood_or_occasion: str = "dreamy_aesthetic"
    subject: str = "solo portrait"
    gear: str = "smartphone"


class ChallengeCompleteRequest(BaseModel):
    challenge_id: str
    notes: str = ""
    image_id: Optional[str] = None


class JournalCreateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)
    caption: str = ""
    memory_note: str = ""
    album_name: str = "Favorites"
    image_id: Optional[str] = None
    edited_filename: Optional[str] = None
    recipe_json: Optional[dict[str, Any]] = None
    mood_tag: str = ""


class RecipeSaveRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)
    filter_name: str
    intensity: float = 1.0
    exposure: float = 0.0
    contrast: float = 0.0
    warmth: float = 0.0
    vignette: float = 0.0
    fade: float = 0.0
    notes: str = ""
