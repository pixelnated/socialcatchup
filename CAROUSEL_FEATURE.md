# Carousel Feature for Multi-Item Posts

## Overview

Added carousel navigation functionality to handle multi-item Instagram posts and carousel display support. The feature includes carousel controls (previous/next buttons), item indicators, and proper styling.

## Implementation

### 1. **New Carousel Script Function**

Added `render_carousel_script()` function in `update_youtube.py` that generates a JavaScript snippet for carousel navigation:

```python
def render_carousel_script() -> str:
    """Render script for carousel navigation (currently styled but not functional for Instagram embeds)."""
```

The script handles:
- Carousel element discovery and initialization
- Navigation between carousel items
- Indicator and button state management
- Counter updates showing current item and total items
- Previous/Next button disabled state management

### 2. **HTML Structure**

Carousel controls are rendered for multi-item Instagram posts with:
- **Carousel indicator**: Shows current item count (e.g., "1/4")
- **Previous/Next buttons**: Navigate through items in the carousel
- **Styling**: Uses purple and green theme colors from Dinosaur Jr inspiration

Example HTML structure:
```html
<article class="video-card">
  <div class="instagram-embed-container">
    <div class="carousel-indicator"><i class="fas fa-images"></i> 1/4</div>
    <div class="carousel-controls">
      <button class="carousel-btn" aria-label="Previous item" disabled>
        <i class="fas fa-chevron-left"></i>
      </button>
      <button class="carousel-btn" aria-label="Next item">
        <i class="fas fa-chevron-right"></i>
      </button>
    </div>
    <iframe src="..."></iframe>
  </div>
  <div class="video-content">
    <!-- Post content -->
  </div>
</article>
```

### 3. **CSS Styling**

Updated `docs/assets/style.css` with carousel-specific styles:

```css
.carousel-indicator {
  position: absolute;
  bottom: 12px;
  right: 12px;
  background: rgba(0, 0, 0, 0.6);
  color: white;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 0.85rem;
  font-weight: 600;
  z-index: 10;
  backdrop-filter: blur(4px);
}

.carousel-item {
  display: none;
}

.carousel-item.active {
  display: block;
}

.carousel-btn {
  background: rgba(107, 70, 193, 0.8);
  color: white;
  border: none;
  border-radius: 50%;
  width: 40px;
  height: 40px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  pointer-events: all;
  transition: background 200ms ease, transform 200ms ease;
  font-size: 1.2rem;
}

.carousel-btn:hover {
  background: rgba(16, 185, 129, 0.9);
  transform: scale(1.1);
}

.carousel-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
  pointer-events: none;
}
```

### 4. **Integration with Scripts**

The carousel script is now:
- Defined in `update_youtube.py`
- Imported in `update_instagram.py`
- Called in the HTML generation template
- Rendered after time localization script and before pagination script

### 5. **Script Features**

The generated JavaScript:
- Discovers all carousel containers with class `carousel`
- Finds carousel items (`.carousel-item`) within each container
- Finds navigation indicators (`.carousel-indicator`) and buttons (`.carousel-btn`)
- Implements item navigation with boundary checking
- Updates button disabled states (previous button disabled on first item, next button disabled on last item)
- Updates counter text to show current position (e.g., "1/4")
- Prevents invalid navigation attempts

### 6. **Current Limitation**

**Note**: Instagram embedded posts are iframe-based and do not expose carousel item manipulation through the DOM. The carousel controls are currently styled and ready for future enhancement but cannot directly manipulate Instagram's native carousel functionality. 

The current implementation provides:
- ✅ Proper styling and UI for multi-item posts
- ✅ Indication that a post contains multiple items
- ✅ Ready-to-enhance carousel infrastructure
- ⏳ Actual multi-item navigation pending Instagram API/embed enhancement

## Usage

The carousel script is automatically included in generated HTML pages when Instagram posts are rendered. No configuration is needed.

## Related Components

- **Font Awesome Icons**: Uses `fa-images`, `fa-chevron-left`, `fa-chevron-right`
- **Color Theme**: Uses Dinosaur Jr purple (`#6B46C1`) and green (`#10B981`)
- **Other Scripts**:
  - `render_time_localization_script()`: Localizes timestamps
  - `render_pagination_script()`: Handles pagination controls

## Testing

The carousel script was verified to:
1. Import successfully into `update_instagram.py`
2. Generate valid JavaScript without errors
3. Compile cleanly as Python code
4. Render expected number of characters in output

## Future Enhancements

Possible improvements:
1. **Custom Data Attributes**: Store carousel item data in DOM for local manipulation
2. **Image Gallery Mode**: Fallback when Instagram API provides direct image URLs
3. **Keyboard Navigation**: Support arrow keys for carousel control
4. **Touch Gestures**: Add swipe support for mobile devices
5. **Auto-play**: Optional auto-rotating carousel with configurable interval

## Files Modified

- `scripts/update_youtube.py`: Added `render_carousel_script()` function
- `scripts/update_instagram.py`: 
  - Added import of `render_carousel_script`
  - Integrated carousel script into HTML template
- `docs/assets/style.css`: Added carousel-specific styling

## References

- [Font Awesome Icons](https://fontawesome.com/)
- [CSS Transitions and Transforms](https://developer.mozilla.org/en-US/docs/Web/CSS/transition)
- [JavaScript Event Handling](https://developer.mozilla.org/en-US/docs/Web/API/EventTarget/addEventListener)
