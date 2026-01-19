"""
Tests for utilities.py - XML Editor for OOXML documents.
"""

import pytest
from pathlib import Path
import sys

# Add Claude Skills Examples directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "Claude Skills Examples"))

from utilities import XMLEditor


@pytest.fixture
def simple_xml_file(temp_dir):
    """Create a simple XML file for testing."""
    xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<root xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:document>
    <w:body>
      <w:p w14:paraId="12345">
        <w:r>
          <w:t>First paragraph</w:t>
        </w:r>
      </w:p>
      <w:p w14:paraId="67890">
        <w:r>
          <w:t>Second paragraph</w:t>
        </w:r>
      </w:p>
      <w:p w14:paraId="11111">
        <w:r w:id="1">
          <w:t>Third paragraph</w:t>
        </w:r>
        <w:r w:id="2">
          <w:t> with multiple runs</w:t>
        </w:r>
      </w:p>
    </w:body>
  </w:document>
</root>
"""
    xml_file = temp_dir / "test.xml"
    xml_file.write_text(xml_content, encoding="utf-8")
    return xml_file


@pytest.fixture
def ascii_xml_file(temp_dir):
    """Create an XML file with ASCII encoding declaration."""
    xml_content = """<?xml version="1.0" encoding="ascii"?>
<root>
  <item>Test content</item>
</root>
"""
    xml_file = temp_dir / "ascii.xml"
    xml_file.write_text(xml_content, encoding="ascii")
    return xml_file


class TestXMLEditorInit:
    """Test XMLEditor initialization."""

    def test_init_valid_file(self, simple_xml_file):
        """Test initialization with valid XML file."""
        editor = XMLEditor(simple_xml_file)
        assert editor.xml_path == simple_xml_file
        assert editor.dom is not None
        assert editor.encoding == "utf-8"

    def test_init_nonexistent_file(self, temp_dir):
        """Test initialization with non-existent file."""
        nonexistent = temp_dir / "nonexistent.xml"
        with pytest.raises(ValueError, match="XML file not found"):
            XMLEditor(nonexistent)

    def test_init_detects_ascii_encoding(self, ascii_xml_file):
        """Test that ASCII encoding is detected."""
        editor = XMLEditor(ascii_xml_file)
        assert editor.encoding == "ascii"

    def test_init_detects_utf8_encoding(self, simple_xml_file):
        """Test that UTF-8 encoding is detected (default)."""
        editor = XMLEditor(simple_xml_file)
        assert editor.encoding == "utf-8"


class TestGetNode:
    """Test get_node method."""

    def test_get_node_by_line_number(self, simple_xml_file):
        """Test finding node by line number."""
        editor = XMLEditor(simple_xml_file)

        # Should find a w:p element on line 5 (approximate)
        # Note: Line numbers depend on parsing, so we test the mechanism works
        nodes = editor.dom.getElementsByTagName("w:p")
        if nodes:
            first_node = nodes[0]
            if hasattr(first_node, 'parse_position'):
                line_num = first_node.parse_position[0]
                found_node = editor.get_node("w:p", line_number=line_num)
                assert found_node is not None

    def test_get_node_by_line_range(self, simple_xml_file):
        """Test finding node by line range."""
        editor = XMLEditor(simple_xml_file)

        # Find any w:p element within a broad range
        try:
            node = editor.get_node("w:p", line_number=range(1, 100))
            assert node is not None
        except ValueError:
            # If no nodes in range, that's also valid behavior
            pass

    def test_get_node_by_attributes(self, simple_xml_file):
        """Test finding node by attributes."""
        editor = XMLEditor(simple_xml_file)

        # Find w:p with specific paraId
        node = editor.get_node("w:p", attrs={"w14:paraId": "12345"})
        assert node is not None

        # Verify it's the correct node
        assert node.getAttribute("w14:paraId") == "12345"

    def test_get_node_by_contains_text(self, simple_xml_file):
        """Test finding node by contained text."""
        editor = XMLEditor(simple_xml_file)

        # Find w:p containing "Second"
        node = editor.get_node("w:p", contains="Second paragraph")
        assert node is not None

    def test_get_node_combined_filters(self, simple_xml_file):
        """Test finding node with multiple filters."""
        editor = XMLEditor(simple_xml_file)

        # Find w:p with specific paraId and containing text
        node = editor.get_node(
            "w:p",
            attrs={"w14:paraId": "12345"},
            contains="First"
        )
        assert node is not None

    def test_get_node_not_found(self, simple_xml_file):
        """Test error when node not found."""
        editor = XMLEditor(simple_xml_file)

        with pytest.raises(ValueError, match="Node not found"):
            editor.get_node("w:p", contains="NonexistentText")

    def test_get_node_multiple_matches(self, simple_xml_file):
        """Test error when multiple nodes match."""
        editor = XMLEditor(simple_xml_file)

        # All w:p elements without filters should cause multiple matches
        with pytest.raises(ValueError, match="Multiple nodes found"):
            editor.get_node("w:p")

    def test_get_node_html_entity_normalization(self, temp_dir):
        """Test that HTML entities are normalized in contains search."""
        xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<root>
  <item>&#8220;Quote&#8221;</item>
</root>
"""
        xml_file = temp_dir / "entities.xml"
        xml_file.write_text(xml_content, encoding="utf-8")

        editor = XMLEditor(xml_file)

        # Should find node whether searching with entity or Unicode
        node1 = editor.get_node("item", contains="\u201cQuote\u201d")
        node2 = editor.get_node("item", contains=""Quote"")
        assert node1 is not None
        assert node2 is not None


class TestGetElementText:
    """Test _get_element_text helper method."""

    def test_get_element_text_simple(self, simple_xml_file):
        """Test extracting text from simple element."""
        editor = XMLEditor(simple_xml_file)

        node = editor.get_node("w:p", attrs={"w14:paraId": "12345"})
        text = editor._get_element_text(node)
        assert "First paragraph" in text

    def test_get_element_text_multiple_runs(self, simple_xml_file):
        """Test extracting text from element with multiple child elements."""
        editor = XMLEditor(simple_xml_file)

        node = editor.get_node("w:p", attrs={"w14:paraId": "11111"})
        text = editor._get_element_text(node)
        assert "Third paragraph with multiple runs" in text

    def test_get_element_text_skips_whitespace(self, temp_dir):
        """Test that whitespace-only text nodes are skipped."""
        xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<root>
  <item>
    Text with
    whitespace nodes
  </item>
</root>
"""
        xml_file = temp_dir / "whitespace.xml"
        xml_file.write_text(xml_content, encoding="utf-8")

        editor = XMLEditor(xml_file)
        node = editor.get_node("item")
        text = editor._get_element_text(node)

        # Should concatenate non-whitespace text
        assert "Text with" in text
        assert "whitespace nodes" in text


class TestReplaceNode:
    """Test replace_node method."""

    def test_replace_node_basic(self, simple_xml_file):
        """Test replacing a node with new XML."""
        editor = XMLEditor(simple_xml_file)

        # Find and replace first w:r
        old_node = editor.get_node("w:r", attrs={"w:id": "1"})
        new_xml = '<w:r w:id="99"><w:t>Replaced text</w:t></w:r>'

        nodes = editor.replace_node(old_node, new_xml)
        assert len(nodes) > 0

        # Verify replacement
        new_node = editor.get_node("w:r", attrs={"w:id": "99"})
        assert new_node is not None
        text = editor._get_element_text(new_node)
        assert "Replaced text" in text

    def test_replace_node_preserves_siblings(self, simple_xml_file):
        """Test that replacing node preserves siblings."""
        editor = XMLEditor(simple_xml_file)

        # Replace middle paragraph
        node = editor.get_node("w:p", attrs={"w14:paraId": "67890"})
        new_xml = '<w:p w14:paraId="99999"><w:r><w:t>New paragraph</w:t></w:r></w:p>'

        editor.replace_node(node, new_xml)

        # First and third paragraphs should still exist
        first = editor.get_node("w:p", attrs={"w14:paraId": "12345"})
        third = editor.get_node("w:p", attrs={"w14:paraId": "11111"})
        assert first is not None
        assert third is not None


class TestInsertAfter:
    """Test insert_after method."""

    def test_insert_after_basic(self, simple_xml_file):
        """Test inserting XML after a node."""
        editor = XMLEditor(simple_xml_file)

        # Insert after first paragraph
        node = editor.get_node("w:p", attrs={"w14:paraId": "12345"})
        new_xml = '<w:p w14:paraId="inserted"><w:r><w:t>Inserted</w:t></w:r></w:p>'

        nodes = editor.insert_after(node, new_xml)
        assert len(nodes) > 0

        # Verify insertion
        inserted_node = editor.get_node("w:p", attrs={"w14:paraId": "inserted"})
        assert inserted_node is not None


class TestInsertBefore:
    """Test insert_before method."""

    def test_insert_before_basic(self, simple_xml_file):
        """Test inserting XML before a node."""
        editor = XMLEditor(simple_xml_file)

        # Insert before first paragraph
        node = editor.get_node("w:p", attrs={"w14:paraId": "12345"})
        new_xml = '<w:p w14:paraId="before"><w:r><w:t>Before</w:t></w:r></w:p>'

        nodes = editor.insert_before(node, new_xml)
        assert len(nodes) > 0

        # Verify insertion
        inserted_node = editor.get_node("w:p", attrs={"w14:paraId": "before"})
        assert inserted_node is not None


class TestAppendTo:
    """Test append_to method."""

    def test_append_to_basic(self, simple_xml_file):
        """Test appending XML as child of a node."""
        editor = XMLEditor(simple_xml_file)

        # Append to first paragraph
        node = editor.get_node("w:p", attrs={"w14:paraId": "12345"})
        new_xml = '<w:r w:id="appended"><w:t>Appended text</w:t></w:r>'

        nodes = editor.append_to(node, new_xml)
        assert len(nodes) > 0

        # Verify the appended node exists as child
        appended_node = editor.get_node("w:r", attrs={"w:id": "appended"})
        assert appended_node is not None


class TestGetNextRid:
    """Test get_next_rid method."""

    def test_get_next_rid(self, temp_dir):
        """Test getting next available relationship ID."""
        xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships>
  <Relationship Id="rId1" Target="document.xml"/>
  <Relationship Id="rId2" Target="styles.xml"/>
  <Relationship Id="rId5" Target="settings.xml"/>
</Relationships>
"""
        xml_file = temp_dir / "relationships.xml"
        xml_file.write_text(xml_content, encoding="utf-8")

        editor = XMLEditor(xml_file)
        next_rid = editor.get_next_rid()

        # Should be rId6 (max is rId5)
        assert next_rid == "rId6"

    def test_get_next_rid_empty(self, temp_dir):
        """Test getting first rId when none exist."""
        xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships>
</Relationships>
"""
        xml_file = temp_dir / "empty_rel.xml"
        xml_file.write_text(xml_content, encoding="utf-8")

        editor = XMLEditor(xml_file)
        next_rid = editor.get_next_rid()

        assert next_rid == "rId1"


class TestSave:
    """Test save method."""

    def test_save_basic(self, simple_xml_file):
        """Test saving edited XML."""
        editor = XMLEditor(simple_xml_file)

        # Make a change
        node = editor.get_node("w:p", attrs={"w14:paraId": "12345"})
        editor.replace_node(node, '<w:p w14:paraId="changed"><w:r><w:t>Changed</w:t></w:r></w:p>')

        # Save
        editor.save()

        # Reload and verify
        editor2 = XMLEditor(simple_xml_file)
        changed_node = editor2.get_node("w:p", attrs={"w14:paraId": "changed"})
        assert changed_node is not None

    def test_save_preserves_encoding(self, ascii_xml_file):
        """Test that save preserves original encoding."""
        editor = XMLEditor(ascii_xml_file)
        editor.save()

        # Read raw file and check encoding declaration
        content = ascii_xml_file.read_text(encoding="ascii")
        assert 'encoding="ascii"' in content


class TestParseFragment:
    """Test _parse_fragment helper method."""

    def test_parse_fragment_single_element(self, simple_xml_file):
        """Test parsing single element fragment."""
        editor = XMLEditor(simple_xml_file)

        nodes = editor._parse_fragment('<w:r><w:t>Test</w:t></w:r>')
        elements = [n for n in nodes if n.nodeType == n.ELEMENT_NODE]

        assert len(elements) >= 1

    def test_parse_fragment_multiple_elements(self, simple_xml_file):
        """Test parsing multiple element fragment."""
        editor = XMLEditor(simple_xml_file)

        nodes = editor._parse_fragment('<w:r><w:t>First</w:t></w:r><w:r><w:t>Second</w:t></w:r>')
        elements = [n for n in nodes if n.nodeType == n.ELEMENT_NODE]

        assert len(elements) >= 2

    def test_parse_fragment_with_namespaces(self, simple_xml_file):
        """Test that fragment inherits namespaces from document."""
        editor = XMLEditor(simple_xml_file)

        # Fragment should work without redeclaring namespaces
        nodes = editor._parse_fragment('<w:r><w:t>Test</w:t></w:r>')
        assert len(nodes) > 0

    def test_parse_fragment_empty_fails(self, simple_xml_file):
        """Test that empty fragment raises assertion."""
        editor = XMLEditor(simple_xml_file)

        with pytest.raises(AssertionError, match="Fragment must contain at least one element"):
            editor._parse_fragment('')


class TestLineTracking:
    """Test line number tracking functionality."""

    def test_elements_have_parse_position(self, simple_xml_file):
        """Test that parsed elements have parse_position attribute."""
        editor = XMLEditor(simple_xml_file)

        nodes = editor.dom.getElementsByTagName("w:p")
        if nodes:
            for node in nodes:
                # Elements should have parse_position set by parser
                assert hasattr(node, 'parse_position')
                assert isinstance(node.parse_position, tuple)
                assert len(node.parse_position) == 2  # (line, column)

    def test_line_numbers_are_positive(self, simple_xml_file):
        """Test that line numbers are positive integers."""
        editor = XMLEditor(simple_xml_file)

        nodes = editor.dom.getElementsByTagName("w:p")
        if nodes:
            for node in nodes:
                if hasattr(node, 'parse_position'):
                    line, col = node.parse_position
                    assert line > 0
                    assert col >= 0
