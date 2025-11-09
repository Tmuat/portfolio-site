"""
Tests for app/content.py - Portfolio content configuration.

Tests verify content structure and helper functions work correctly.
"""

import pytest

from app import content


class TestPersonalInfo:
    """Test personal information structure."""

    def test_personal_info_has_required_fields(self):
        """Personal info should contain all required fields."""
        required_fields = ["name", "title", "tagline", "bio", "email", "avatar_image"]
        for field in required_fields:
            assert field in content.PERSONAL_INFO
            assert content.PERSONAL_INFO[field] is not None

    def test_bio_is_non_empty_string(self):
        """Bio should be a non-empty string."""
        assert isinstance(content.PERSONAL_INFO["bio"], str)
        assert len(content.PERSONAL_INFO["bio"]) > 0


class TestSocialLinks:
    """Test social links configuration."""

    def test_social_links_structure(self):
        """Social links should be a dictionary."""
        assert isinstance(content.SOCIAL_LINKS, dict)

    def test_get_social_links_active_filters_empty(self):
        """Helper should return only non-empty social links."""
        active_links = content.get_social_links_active()
        for url in active_links.values():
            assert url != ""
            assert url is not None


class TestSkills:
    """Test skills and tech stack structure."""

    def test_skills_has_categories(self):
        """Skills should be organized by category."""
        assert isinstance(content.SKILLS, dict)
        assert len(content.SKILLS) > 0

    def test_each_category_has_skills_list(self):
        """Each category should contain a list of skills."""
        for category, skills in content.SKILLS.items():
            assert isinstance(skills, list)
            assert len(skills) > 0

    def test_each_skill_has_name_and_icon(self):
        """Each skill should have 'name' and 'icon' fields."""
        for category, skills in content.SKILLS.items():
            for skill in skills:
                assert "name" in skill
                assert "icon" in skill
                assert isinstance(skill["name"], str)
                assert isinstance(skill["icon"], str)

    def test_get_all_skills_flat_returns_list(self):
        """Helper should flatten all skills into a single list."""
        all_skills = content.get_all_skills_flat()
        assert isinstance(all_skills, list)
        assert len(all_skills) > 0

    def test_all_skills_flat_contains_dictionaries(self):
        """Flattened skills should be dictionaries with name and icon."""
        all_skills = content.get_all_skills_flat()
        for skill in all_skills:
            assert isinstance(skill, dict)
            assert "name" in skill
            assert "icon" in skill


class TestProjects:
    """Test projects/portfolio structure."""

    def test_projects_is_list(self):
        """Projects should be a list."""
        assert isinstance(content.PROJECTS, list)
        assert len(content.PROJECTS) > 0

    def test_each_project_has_required_fields(self):
        """Each project should have required fields."""
        required_fields = ["title", "description", "tech_stack", "image"]
        for project in content.PROJECTS:
            for field in required_fields:
                assert field in project, f"Project missing field: {field}"

    def test_project_tech_stack_is_list(self):
        """Tech stack should be a list of strings."""
        for project in content.PROJECTS:
            assert isinstance(project["tech_stack"], list)
            assert len(project["tech_stack"]) > 0
            for tech in project["tech_stack"]:
                assert isinstance(tech, str)

    def test_get_featured_projects_filters_correctly(self):
        """Helper should return only featured projects."""
        featured = content.get_featured_projects()
        assert isinstance(featured, list)
        for project in featured:
            assert project.get("featured") is True

    def test_at_least_one_featured_project(self):
        """There should be at least one featured project."""
        featured = content.get_featured_projects()
        assert len(featured) >= 1


class TestSections:
    """Test section headings and descriptions."""

    def test_sections_has_required_sections(self):
        """Should have all main sections defined."""
        required_sections = ["about", "skills", "projects", "contact"]
        for section in required_sections:
            assert section in content.SECTIONS

    def test_each_section_has_heading(self):
        """Each section should have a heading."""
        for section_name, section_data in content.SECTIONS.items():
            assert "heading" in section_data
            assert isinstance(section_data["heading"], str)
            assert len(section_data["heading"]) > 0


class TestCTAButtons:
    """Test call-to-action buttons configuration."""

    def test_cta_buttons_has_primary_and_secondary(self):
        """Should have primary and secondary CTA buttons."""
        assert "primary" in content.CTA_BUTTONS
        assert "secondary" in content.CTA_BUTTONS

    def test_each_cta_has_required_fields(self):
        """Each CTA should have text, action, and icon."""
        for button_type, button_data in content.CTA_BUTTONS.items():
            assert "text" in button_data
            assert "action" in button_data
            assert "icon" in button_data
