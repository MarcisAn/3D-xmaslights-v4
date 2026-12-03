'use client'

import { Card } from '@/components/ui/card'


export function TreeVisualizer() {
  return (
    <Card className="overflow-hidden border-0 bg-card/95 backdrop-blur-md shadow-2xl">
      <div className="relative aspect-video w-full bg-background/90">
        <iframe
          src={"http://localhost:5173/"}
          className="h-full w-full"
          style={{width: "300px", height: "300px", margin: "auto", overflow: "hidden"}}
        />
      </div>
    </Card>
  );
}
