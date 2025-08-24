import os
from ciscoconfparse import CiscoConfParse

def parse_configs(config_dir):
    parsed = {}
    for filename in os.listdir(config_dir):
        if filename.endswith('.dump'):
            device_id = filename.split('.')[0]  # e.g., 'R1' or 'S1'
            filepath = os.path.join(config_dir, filename)
            parse = CiscoConfParse(filepath, factory=True, ignore_blank_lines=True)  # Suppress warnings
            
            device_data = {
                'type': 'switch' if device_id.startswith('S') else 'router',  # Simple assumption
                'interfaces': [],
                'neighbors': [],
                'protocols': [],
                'vlan': '1'  # Default
            }
            
            # Interfaces
            interfaces = parse.find_objects(r'^interface')
            for intf in interfaces:
                ip, bandwidth, mtu, vlan, gateway = None, '1000', '1500', device_data['vlan'], None
                
                ip_line = intf.re_search_children(r'ip address')
                if ip_line:
                    parts = ip_line[0].text.strip().split()
                    if len(parts) > 2:
                        ip = parts[2]

                bw_line = intf.re_search_children(r'bandwidth')
                if bw_line:
                    parts = bw_line[0].text.strip().split()
                    if len(parts) > 1:
                        bandwidth = parts[1]

                mtu_line = intf.re_search_children(r'mtu')
                if mtu_line:
                    parts = mtu_line[0].text.strip().split()
                    if len(parts) > 1:
                        mtu = parts[1]

                vlan_line = intf.re_search_children(r'switchport access vlan')
                if vlan_line:
                    parts = vlan_line[0].text.strip().split()
                    if len(parts) > 3:
                        vlan = parts[3]

                gw_line = intf.re_search_children(r'ip default-gateway')
                if gw_line:
                    parts = gw_line[0].text.strip().split()
                    if len(parts) > 2:
                        gateway = parts[2]

                device_data['interfaces'].append({
                    'ip': ip, 'bandwidth': bandwidth, 'mtu': mtu, 'vlan': vlan, 'gateway': gateway
                })
            
            # Neighbors and protocols
            neighbors = parse.find_objects(r'neighbor')
            for neigh in neighbors:
                parts = neigh.text.strip().split()
                if len(parts) > 1:
                    device_data['neighbors'].append(parts[1])
            
            ospf = parse.find_objects(r'router ospf')
            if ospf:
                device_data['protocols'].append('OSPF')
            bgp = parse.find_objects(r'router bgp')
            if bgp:
                device_data['protocols'].append('BGP')
            
            parsed[device_id] = device_data
    
    return parsed