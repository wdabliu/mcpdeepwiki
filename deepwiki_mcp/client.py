import logging
import sys
import asyncio
from playwright.async_api import async_playwright

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stderr)]
)
logger = logging.getLogger("DeepWikiClient")

# Timeout configurations for different research modes
MODE_TIMEOUTS = {
    'fast': {
        'max_wait': 60,           # Maximum total wait time in seconds
        'stable_checks': 3,        # Number of stable iterations required
        'check_interval': 1.0      # Seconds between stability checks
    },
    'deep': {
        'max_wait': 180,          # 3 minutes for Deep Research
        'stable_checks': 5,        # More checks to ensure completeness
        'check_interval': 2.0      # Less frequent checks for longer processing
    },
    'codemap': {
        'max_wait': 150,          # 2.5 minutes for Codemap
        'stable_checks': 4,
        'check_interval': 1.5
    }
}

class DeepWikiClient:
    def __init__(self, headless: bool = True):
        self.headless = headless

    async def _select_mode(self, page, mode: str):
        """
        Selects the research mode (Fast, Deep Research, or Codemap).
        
        Args:
            page: Playwright page object
            mode: The mode to select ('fast', 'deep', 'codemap')
        """
        try:
            logger.info(f"Selecting research mode: {mode}")
            
            # Map mode names to UI text
            mode_map = {
                'fast': 'Fast',
                'deep': 'Deep Research',
                'codemap': 'Codemap'
            }
            target_mode_text = mode_map[mode]
            
            # Try to find and click the mode selector button
            # Common patterns for dropdown triggers
            possible_selectors = [
                'button:has-text("Fast")',
                '[data-radix-menu-trigger]',
                'button[id^="radix"]',
                'button:has(svg)',  # Buttons with icons
            ]
            
            trigger_found = False
            for selector in possible_selectors:
                try:
                    await page.wait_for_selector(selector, timeout=5000)
                    await page.click(selector)
                    trigger_found = True
                    logger.info(f"Clicked mode selector using: {selector}")
                    break
                except Exception:
                    continue
            
            if not trigger_found:
                logger.warning("Could not find mode selector button. Mode selection may not work.")
                return
            
            # Wait for menu to appear
            await page.wait_for_selector('div[role="menu"]', timeout=5000)
            
            # Find and click the desired mode
            # Look for the menuitem that contains the target mode text
            menu_items = await page.query_selector_all('div[role="menuitem"]')
            
            for item in menu_items:
                text_content = await item.inner_text()
                if target_mode_text in text_content:
                    await item.click()
                    logger.info(f"Selected mode: {target_mode_text}")
                    await asyncio.sleep(0.5)  # Wait for mode to be applied
                    return
            
            logger.warning(f"Could not find mode option: {target_mode_text}")
            
        except Exception as e:
            logger.warning(f"Error selecting mode: {e}. Continuing with default mode.")
    
    async def _wait_for_processing_complete(self, page, mode: str):
        """
        Waits for processing indicators to disappear (e.g., "Thinking..." in Deep Research).
        
        Args:
            page: Playwright page object
            mode: The current research mode
        """
        if mode == 'fast':
            # Fast mode doesn't show processing indicators
            return
        
        try:
            logger.info(f"Waiting for {mode} mode processing to complete...")
            
            # Indicators that show processing is ongoing
            processing_indicators = [
                'text="Thinking..."',
                'text="Deep"',
                '[class*="loading"]',
                '[class*="spinner"]',
                '[aria-busy="true"]'
            ]
            
            config = MODE_TIMEOUTS[mode]
            timeout_ms = config['max_wait'] * 1000
            
            for indicator in processing_indicators:
                try:
                    # Try to find the indicator with a short timeout
                    element = await page.wait_for_selector(indicator, timeout=3000)
                    if element:
                        logger.info(f"Found processing indicator: {indicator}, waiting for completion...")
                        # Wait for it to disappear
                        await page.wait_for_selector(indicator, state='hidden', timeout=timeout_ms)
                        logger.info(f"Processing indicator disappeared")
                except Exception:
                    # Indicator not found or already disappeared
                    continue
                    
        except Exception as e:
            logger.debug(f"No processing indicators found or error: {e}")
    
    
    async def query_repo(self, repo_path: str, question: str, mode: str = 'fast') -> str:
        """
        Queries DeepWiki for a specific repository.
        
        Args:
            repo_path: The GitHub repository path (e.g., "fastapi/fastapi")
            question: The question to ask about the repository
            mode: Research mode - 'fast' (default), 'deep', or 'codemap'
            
        Returns:
            The text response from DeepWiki with code blocks if available
        """
        # Validate mode
        valid_modes = ['fast', 'deep', 'codemap']
        mode = mode.lower()
        if mode not in valid_modes:
            raise ValueError(f"Invalid mode: {mode}. Must be one of {valid_modes}")
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            context = await browser.new_context()
            page = await context.new_page()
            
            try:
                # Construct the DeepWiki URL for the repo
                # User suggested format: https://deepwiki.com/<owner>/<repo> without github.com prefix
                url = f"https://deepwiki.com/{repo_path}"
                logger.info(f"Navigating to {url}...")
                await page.goto(url, timeout=60000)
                
                # Check if we were redirected or hit a 404
                if "404" in page.url:
                    logger.error(f"Repository not found or 404 error at {page.url}")
                    return "Error: Repository not found (404)."
                
                # Select research mode if not 'fast' (default)
                if mode != 'fast':
                    await self._select_mode(page, mode)
                
                # Wait for the chat input to be available
                # Based on user feedback: textarea[data-deepwiki-input="question"]
                input_selector = 'textarea[data-deepwiki-input="question"]'
                try:
                    logger.info(f"Waiting for input selector: {input_selector}")
                    await page.wait_for_selector(input_selector, timeout=30000)
                except Exception:
                    logger.error("Input selector not found. Dumping page content to debug_dump.html")
                    content = await page.content()
                    with open("debug_dump.html", "w", encoding="utf-8") as f:
                        f.write(content)
                    return "Error: Could not find chat input field on DeepWiki page."
                
                # Type the question
                logger.info(f"Sending question: {question}")
                await page.fill(input_selector, question)
                await page.press(input_selector, "Enter")
                
                logger.info("Question sent, waiting for response...")
                
                # Wait for processing to complete (for Deep Research and Codemap)
                await self._wait_for_processing_complete(page, mode)
                
                # Dynamic wait for response completion based on mode
                logger.info(f"Waiting for {mode} mode response stream to complete...")
                
                # Get timeout configuration for the current mode
                config = MODE_TIMEOUTS[mode]
                logger.info(f"Mode: {mode}, Max wait: {config['max_wait']}s, Check interval: {config['check_interval']}s")
                
                # 1. First wait for some content to appear
                # The response usually appears in a container with class 'prose' or similar
                await asyncio.sleep(2) 
                
                previous_text = ""
                stable_count = 0
                check_interval = config['check_interval']
                required_stable_iterations = config['stable_checks']
                max_iterations = int(config['max_wait'] / config['check_interval'])
                
                # Selector for the message content
                # This should match what we use for extraction later
                js_extract_last_message = """() => {
                    const messages = document.querySelectorAll('.prose, .prose-custom, .markdown-body, [data-testid="message-content"]');
                    if (messages.length > 0) {
                        return messages[messages.length - 1].innerText;
                    }
                    return ""; 
                }"""

                for i in range(max_iterations):
                    current_text = await page.evaluate(js_extract_last_message)
                    
                    if current_text and current_text == previous_text:
                        stable_count += 1
                        logger.debug(f"[{mode}] Iteration {i+1}/{max_iterations}: Response stable {stable_count}/{required_stable_iterations}, Length: {len(current_text)}")
                    else:
                        if current_text:
                            logger.debug(f"[{mode}] Iteration {i+1}/{max_iterations}: Response updated, Length: {len(current_text)}")
                        stable_count = 0
                        
                    previous_text = current_text
                    
                    # If we have text and it's been stable, we are done
                    if stable_count >= required_stable_iterations and len(current_text) > 50: # Assume a valid answer has at least 50 chars
                        logger.info(f"Response stabilized after {i+1} iterations ({(i+1)*check_interval:.1f}s)")
                        break
                        
                    await asyncio.sleep(check_interval)
                else:
                    logger.warning("Timed out waiting for response to stabilize.")

                # Extract structured data: text and code blocks
                logger.info("Extracting response text and code blocks...")
                
                js_extract_structured = """() => {
                    const result = {
                        text: '',
                        code_blocks: []
                    };
                    
                    // Track seen code blocks to avoid duplicates
                    const seenBlocks = new Set();
                    
                    // Extract main text response from the last message
                    const messages = document.querySelectorAll('.prose, .prose-custom, .markdown-body, [data-testid="message-content"]');
                    if (messages.length > 0) {
                        result.text = messages[messages.length - 1].innerText;
                    }
                    
                    // Helper function to extract code from a container
                    function extractCodeFromContainer(container, fileName) {
                        const codeElement = container.querySelector('code, pre');
                        if (!codeElement) return null;
                        
                        const lines = [];
                        const codeSpans = codeElement.querySelectorAll('span[style*="display: block"], span[style*="display:block"]');
                        
                        if (codeSpans.length > 0) {
                            codeSpans.forEach(lineSpan => {
                                const lineNumElement = lineSpan.querySelector('.linenumber, [class*="line-number"], [class*="lineNumber"]');
                                const lineNum = lineNumElement ? lineNumElement.textContent.trim() : '';
                                
                                let lineText = lineSpan.textContent;
                                if (lineNum) {
                                    lineText = lineText.replace(lineNum, '').trim();
                                }
                                
                                if (lineText.length > 0) {
                                    lines.push({
                                        number: lineNum,
                                        content: lineText
                                    });
                                }
                            });
                        } else {
                            // Fallback: extract all text from code element
                            const codeText = codeElement.textContent;
                            if (codeText) {
                                codeText.split('\\n').forEach((line, idx) => {
                                    if (line.trim().length > 0) {
                                        lines.push({
                                            number: String(idx + 1),
                                            content: line
                                        });
                                    }
                                });
                            }
                        }
                        
                        return lines.length > 0 ? { file: fileName, lines: lines } : null;
                    }
                    
                    // Helper to create unique key for deduplication
                    function getBlockKey(block) {
                        const content = block.lines.map(l => l.content).join('');
                        return block.file + '|' + content.substring(0, 100);
                    }
                    
                    // Strategy 1: Extract from clickable snippets and citations (Deep Research)
                    const codeSnippets = document.querySelectorAll('.clickable-snippet, [class*="citation-"]');
                    codeSnippets.forEach(snippet => {
                        let fileContainer = snippet.closest('[id^="file-"]');
                        let fileName = 'unknown';
                        
                        if (fileContainer) {
                            const fileId = fileContainer.id;
                            const match = fileId.match(/file-Repo (.+?):\\s*(.+)/);
                            if (match) {
                                fileName = match[1] + ': ' + match[2];
                            } else {
                                fileName = fileId.replace('file-', '');
                            }
                        }
                        
                        const block = extractCodeFromContainer(snippet, fileName);
                        if (block) {
                            const key = getBlockKey(block);
                            if (!seenBlocks.has(key)) {
                                seenBlocks.add(key);
                                result.code_blocks.push(block);
                            }
                        }
                    });
                    
                    // Strategy 2: Extract from file tabs panel (Codemap mode)
                    // The Codemap shows files in tabs on the right side
                    const tabPanels = document.querySelectorAll('[role="tabpanel"], [class*="tab-content"], [class*="code-panel"]');
                    tabPanels.forEach(panel => {
                        // Try to find the filename from the tab or panel header
                        let fileName = 'unknown';
                        const tabHeader = panel.closest('[role="tablist"]')?.querySelector('[aria-selected="true"]');
                        if (tabHeader) {
                            fileName = tabHeader.textContent.trim();
                        }
                        
                        // Alternative: look for filename in panel itself
                        const fileHeader = panel.querySelector('[class*="file-name"], [class*="filename"], h3, h4');
                        if (fileHeader) {
                            fileName = fileHeader.textContent.trim();
                        }
                        
                        const block = extractCodeFromContainer(panel, fileName);
                        if (block) {
                            const key = getBlockKey(block);
                            if (!seenBlocks.has(key)) {
                                seenBlocks.add(key);
                                result.code_blocks.push(block);
                            }
                        }
                    });
                    
                    // Strategy 3: Extract from file containers with IDs (fallback)
                    const fileContainers = document.querySelectorAll('[id^="file-"]');
                    fileContainers.forEach(container => {
                        const fileId = container.id;
                        let fileName = fileId.replace('file-', '');
                        const match = fileId.match(/file-Repo (.+?):\\s*(.+)/);
                        if (match) {
                            fileName = match[1] + ': ' + match[2];
                        }
                        
                        const block = extractCodeFromContainer(container, fileName);
                        if (block) {
                            const key = getBlockKey(block);
                            if (!seenBlocks.has(key)) {
                                seenBlocks.add(key);
                                result.code_blocks.push(block);
                            }
                        }
                    });
                    
                    return JSON.stringify(result);
                }"""
                
                extracted_json = await page.evaluate(js_extract_structured)
                import json
                extracted_data = json.loads(extracted_json)
                
                # Format the response as markdown
                response_parts = []
                
                # Add main text
                if extracted_data.get('text'):
                    response_parts.append("## Respuesta\n")
                    response_parts.append(extracted_data['text'])
                    response_parts.append("\n")
                
                # Add code blocks if any
                if extracted_data.get('code_blocks'):
                    response_parts.append("\n## Código Referenciado\n")
                    
                    for idx, block in enumerate(extracted_data['code_blocks']):
                        file_name = block.get('file', 'unknown')
                        lines = block.get('lines', [])
                        
                        if lines:
                            response_parts.append(f"\n### Archivo: {file_name}\n")
                            
                            # Determine line range
                            line_numbers = [int(l['number']) for l in lines if l['number'].isdigit()]
                            if line_numbers:
                                min_line = min(line_numbers)
                                max_line = max(line_numbers)
                                response_parts.append(f"**Líneas {min_line}-{max_line}**\n")
                            
                            # Add code block
                            # Try to infer language from file extension
                            lang = 'c'  # default
                            if '.py' in file_name:
                                lang = 'python'
                            elif '.js' in file_name or '.ts' in file_name:
                                lang = 'javascript'
                            elif '.java' in file_name:
                                lang = 'java'
                            
                            response_parts.append(f"```{lang}\n")
                            for line in lines:
                                # Include line number as comment for reference
                                response_parts.append(f"{line['content']}\n")
                            response_parts.append("```\n")
                
                result = ''.join(response_parts)
                
                # Fallback if no structured data
                if not result.strip():
                    logger.warning("No structured data extracted, falling back to body text")
                    result = await page.evaluate("() => document.body.innerText")
                
                return result
                
            except Exception as e:
                logger.exception("An error occurred during DeepWiki query")
                return f"Error querying DeepWiki: {str(e)}"
            finally:
                await browser.close()

if __name__ == "__main__":
    # Test execution
    # Use headless=False for manual verification if needed, but True for CI
    client = DeepWikiClient(headless=True) 
    repo = "sickn33/antigravity-awesome-skills"
    q = "What is this tool?"
    logger.info(f"Asking about {repo}...")
    result = asyncio.run(client.query_repo(repo, q))
    logger.info("Response received:")
    print(result)
