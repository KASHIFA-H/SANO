import { useEffect, useRef, useState } from 'react'

interface AnimatedFlipCardProps {
  children: React.ReactNode
  className?: string
  delay?: number
}

export function AnimatedFlipCard({ children, className = '', delay = 0 }: AnimatedFlipCardProps) {
  const cardRef = useRef<HTMLDivElement>(null)
  const [isVisible, setIsVisible] = useState(false)

  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          // If it's intersecting, trigger the animation
          if (entry.isIntersecting) {
            setIsVisible(true)
          } else {
            // When it leaves the viewport, reset the state so it can animate again
            setIsVisible(false)
          }
        })
      },
      {
        threshold: 0.1, // Trigger when 10% of the element is visible
        rootMargin: '0px'
      }
    )

    if (cardRef.current) {
      observer.observe(cardRef.current)
    }

    return () => {
      if (cardRef.current) {
        observer.unobserve(cardRef.current)
      }
    }
  }, [])

  return (
    <div
      ref={cardRef}
      className={`${className} ${isVisible ? 'animate-flip-in opacity-100' : 'opacity-0'}`}
      style={{ animationDelay: `${delay}ms` }}
    >
      {children}
    </div>
  )
}
