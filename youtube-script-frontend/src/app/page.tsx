'use client';

import { useState } from 'react';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Badge } from '@/components/ui/badge';
import { Loader2, Copy, CheckCheck } from 'lucide-react';

export default function Home() {
  const [activeTab, setActiveTab] = useState('generate');
  const [loading, setLoading] = useState(false);
  const [input, setInput] = useState('');
  const [output, setOutput] = useState('');
  const [previousTone, setPreviousTone] = useState('');
  const [copied, setCopied] = useState(false);

  const examplePrompts = [
    'AI agents will change education',
    'The 80/20 rule for productivity',
    'Why morning coffee ruins your energy',
    'Startup burnout and how to avoid it'
  ];

  const handleSubmit = async (action: string) => {
    setLoading(true);
    setOutput('');

    try {
      const response = await fetch('/api/agent', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          action,
          input: action === 'replicate' ? { previousTone, newTopic: input } : input
        })
      });

      const data = await response.json();

      if (data.success) {
        if (action === 'analyze') {
          setOutput(data.data.analysis);
          setPreviousTone(data.data.analysis);
        } else {
          setOutput(data.data.script);
        }
      } else {
        setOutput('Error: ' + data.error);
      }
    } catch (error) {
      setOutput('Error: Failed to connect to agent');
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = () => {
    navigator.clipboard.writeText(output);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <main className="min-h-screen bg-gradient-to-br from-purple-500 via-blue-500 to-indigo-600">
      <div className="container mx-auto px-4 py-12">
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold text-white mb-4">
            🎬 YouTube Script Creator
          </h1>
          <p className="text-xl text-white/90">
            AI-powered script generation with dynamic hooks and tone analysis
          </p>
        </div>

        <Card className="max-w-4xl mx-auto">
          <CardHeader>
            <CardTitle>Create Viral YouTube Shorts Scripts</CardTitle>
            <CardDescription>
              Generate engaging 30-90 second scripts with AI-powered hooks and style replication
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Tabs value={activeTab} onValueChange={setActiveTab}>
              <TabsList className="grid w-full grid-cols-3">
                <TabsTrigger value="generate">Generate</TabsTrigger>
                <TabsTrigger value="analyze">Analyze</TabsTrigger>
                <TabsTrigger value="replicate">Replicate</TabsTrigger>
              </TabsList>

              <TabsContent value="generate" className="space-y-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Script Topic</label>
                  <Textarea
                    placeholder="Create a YouTube short script about..."
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    rows={4}
                  />
                  <div className="flex flex-wrap gap-2 mt-2">
                    {examplePrompts.map((prompt) => (
                      <Badge
                        key={prompt}
                        variant="secondary"
                        className="cursor-pointer hover:bg-primary hover:text-primary-foreground"
                        onClick={() => setInput(`Create a script about ${prompt}`)}
                      >
                        {prompt}
                      </Badge>
                    ))}
                  </div>
                </div>

                <Button
                  onClick={() => handleSubmit('generate')}
                  disabled={loading || !input}
                  className="w-full"
                >
                  {loading ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Generating...
                    </>
                  ) : (
                    'Generate Script'
                  )}
                </Button>

                {output && (
                  <div className="relative">
                    <Button
                      variant="outline"
                      size="sm"
                      className="absolute right-2 top-2"
                      onClick={copyToClipboard}
                    >
                      {copied ? (
                        <CheckCheck className="h-4 w-4" />
                      ) : (
                        <Copy className="h-4 w-4" />
                      )}
                    </Button>
                    <Textarea
                      value={output}
                      readOnly
                      rows={15}
                      className="font-mono text-sm"
                    />
                  </div>
                )}
              </TabsContent>

              <TabsContent value="analyze" className="space-y-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Transcript to Analyze</label>
                  <Textarea
                    placeholder="Paste your transcript here..."
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    rows={6}
                  />
                </div>

                <Button
                  onClick={() => handleSubmit('analyze')}
                  disabled={loading || !input}
                  className="w-full"
                >
                  {loading ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Analyzing...
                    </>
                  ) : (
                    'Analyze Tone'
                  )}
                </Button>

                {output && (
                  <div className="relative">
                    <Button
                      variant="outline"
                      size="sm"
                      className="absolute right-2 top-2"
                      onClick={copyToClipboard}
                    >
                      {copied ? (
                        <CheckCheck className="h-4 w-4" />
                      ) : (
                        <Copy className="h-4 w-4" />
                      )}
                    </Button>
                    <Textarea
                      value={output}
                      readOnly
                      rows={12}
                      className="font-mono text-sm"
                    />
                  </div>
                )}
              </TabsContent>

              <TabsContent value="replicate" className="space-y-4">
                {previousTone ? (
                  <>
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Previous Tone Analysis</label>
                      <Textarea
                        value={previousTone}
                        readOnly
                        rows={4}
                        className="bg-muted text-sm"
                      />
                    </div>

                    <div className="space-y-2">
                      <label className="text-sm font-medium">New Topic</label>
                      <Textarea
                        placeholder="Write a script about..."
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        rows={3}
                      />
                    </div>

                    <Button
                      onClick={() => handleSubmit('replicate')}
                      disabled={loading || !input}
                      className="w-full"
                    >
                      {loading ? (
                        <>
                          <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                          Replicating...
                        </>
                      ) : (
                        'Replicate Tone'
                      )}
                    </Button>

                    {output && (
                      <div className="relative">
                        <Button
                          variant="outline"
                          size="sm"
                          className="absolute right-2 top-2"
                          onClick={copyToClipboard}
                        >
                          {copied ? (
                            <CheckCheck className="h-4 w-4" />
                          ) : (
                            <Copy className="h-4 w-4" />
                          )}
                        </Button>
                        <Textarea
                          value={output}
                          readOnly
                          rows={15}
                          className="font-mono text-sm"
                        />
                      </div>
                    )}
                  </>
                ) : (
                  <div className="text-center py-8 text-muted-foreground">
                    <p>Please analyze a transcript first to use tone replication.</p>
                    <Button
                      variant="outline"
                      className="mt-4"
                      onClick={() => setActiveTab('analyze')}
                    >
                      Go to Analyze Tab
                    </Button>
                  </div>
                )}
              </TabsContent>
            </Tabs>
          </CardContent>
        </Card>

        <div className="text-center mt-8 text-white/80">
          <p>Built with ❤️ by Ehonor Joshua | Powered by Fetch.ai uAgents</p>
        </div>
      </div>
    </main>
  );
}
