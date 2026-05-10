document.addEventListener('DOMContentLoaded', () => {
    const generateBtn = document.getElementById('generate-btn');
    const storyboardSection = document.getElementById('storyboard-section');
    const storyboardGrid = document.getElementById('storyboard-grid');
    const template = document.getElementById('panel-template');

    generateBtn.addEventListener('click', async () => {
        const narrative = document.getElementById('narrative').value.trim();
        const style = document.getElementById('style').value;

        if (!narrative) {
            alert('Please enter a narrative.');
            return;
        }



        // Lock button
        generateBtn.disabled = true;
        generateBtn.textContent = 'Segmenting text...';
        
        try {
            // 1. Segment text
            const segmentRes = await fetch('/api/segment', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ narrative })
            });

            if (!segmentRes.ok) {
                const err = await segmentRes.json();
                throw new Error(err.detail || 'Segmentation failed');
            }

            const { segments } = await segmentRes.json();
            
            // Setup UI
            storyboardGrid.innerHTML = '';
            storyboardSection.classList.remove('hidden');
            
            // Create placeholders for all panels
            const panels = [];
            for (const scene of segments) {
                const clone = template.content.cloneNode(true);
                const panelDiv = clone.querySelector('.panel');
                panelDiv.querySelector('.panel-text').textContent = scene;
                
                // Add event listener for expand prompt button
                const expandBtn = clone.querySelector('.expand-prompt-btn');
                const refinedPromptEl = clone.querySelector('.refined-prompt');
                expandBtn.addEventListener('click', () => {
                    refinedPromptEl.classList.toggle('hidden');
                    expandBtn.textContent = refinedPromptEl.classList.contains('hidden') 
                        ? 'Show Refined Prompt' : 'Hide Refined Prompt';
                });

                storyboardGrid.appendChild(clone);
                // Getting reference to the newly appended element
                panels.push({
                    el: storyboardGrid.lastElementChild,
                    scene: scene
                });
            }

            // 2. Generate images sequentially to avoid aggressive rate limits
            generateBtn.textContent = `Generating Panels... (0/${segments.length})`;
            
            for (let i = 0; i < panels.length; i++) {
                const panelObj = panels[i];
                const panelEl = panelObj.el;
                
                try {
                    const imgRes = await fetch('/api/generate-panel', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            scene: panelObj.scene,
                            style: style
                        })
                    });

                    if (!imgRes.ok) {
                        const err = await imgRes.json();
                        throw new Error(err.detail || 'Generation failed');
                    }

                    const data = await imgRes.json();
                    
                    // Update Panel UI
                    const imgEl = panelEl.querySelector('.panel-image');
                    const loaderEl = panelEl.querySelector('.loader');
                    const refinedPromptEl = panelEl.querySelector('.refined-prompt');
                    
                    imgEl.src = data.image_url;
                    imgEl.onload = () => {
                        loaderEl.classList.add('hidden');
                        imgEl.classList.remove('hidden');
                    };
                    
                    refinedPromptEl.textContent = data.refined_prompt;

                } catch (err) {
                    console.error("Error generating panel:", err);
                    const loaderEl = panelEl.querySelector('.loader');
                    loaderEl.style.borderTopColor = 'red';
                    panelEl.querySelector('.panel-text').textContent += ' ❌ (Failed to generate image)';
                }
                
                generateBtn.textContent = `Generating Panels... (${i + 1}/${segments.length})`;
            }

            generateBtn.textContent = 'Storyboard Complete!';

        } catch (error) {
            console.error(error);
            alert(`Error: ${error.message}`);
            generateBtn.textContent = 'Generate Storyboard';
        } finally {
            generateBtn.disabled = false;
        }
    });
});
