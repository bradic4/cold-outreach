export type ViewId = 'website' | 'whatsapp' | 'physician';

export type MessageSender = 'patient' | 'bot' | 'physician' | 'system';

export interface ChatMessage {
  id: string;
  sender: MessageSender;
  text: string;
  timestamp: string;
  link?: {
    label: string;
    url: string;
  };
}

export interface ServiceItem {
  name: string;
  category: 'Podologija' | 'Dermatologija i nega lica' | 'Opšta medicina';
  price: string;
  note?: string;
}
