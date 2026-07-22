export function Logo({ size = 'md' }: { size?: 'sm' | 'md' | 'lg' | 'xl' }) {
  // SANO logo image inherently contains the text, so we just render the image.
  const sizeMap = {
    sm: 'w-48', // Used in navbar
    md: 'w-64',
    lg: 'w-96',
    xl: 'w-[40rem]', // Used in splash/intro
  }

  return (
    <div className={`flex items-center justify-center ${sizeMap[size]}`}>
      <img
        src="/sano-logo.png"
        alt="SANO Logo"
        className="w-full h-auto object-contain"
      />
    </div>
  )
}
